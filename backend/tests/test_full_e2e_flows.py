import pytest


async def login_as(client, identifier: str, password: str) -> dict:
    r = await client.post("/api/v1/auth/login", json={"identifier": identifier, "password": password})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.asyncio
async def test_health_and_three_role_rbac_and_idor(test_client):
    h = await test_client.get("/health")
    assert h.status_code == 200
    assert h.json()["status"] == "ok"

    student = await login_as(test_client, "be_minh", "123456")
    parent1 = await login_as(test_client, "phuhuynh@qmath.vn", "123456")
    admin = await login_as(test_client, "admin@qmath.vn", "admin123")

    stu_hdr = {"Authorization": f"Bearer {student['access_token']}"}
    par1_hdr = {"Authorization": f"Bearer {parent1['access_token']}"}
    adm_hdr = {"Authorization": f"Bearer {admin['access_token']}"}

    # RBAC: student cannot access /parent or /admin
    assert (await test_client.get("/api/v1/parent/children", headers=stu_hdr)).status_code == 403
    assert (await test_client.get("/api/v1/admin/overview", headers=stu_hdr)).status_code == 403
    # RBAC: parent cannot access /admin
    assert (await test_client.get("/api/v1/admin/overview", headers=par1_hdr)).status_code == 403
    # Admin can access /admin
    assert (await test_client.get("/api/v1/admin/overview", headers=adm_hdr)).status_code == 200

    # IDOR Prevention: register a second unrelated parent & try reading be_minh's dashboard
    reg_p2 = await test_client.post(
        "/api/v1/auth/register/parent",
        json={"email": "other_parent@qmath.vn", "password": "password123", "full_name": "Phụ huynh Khác"},
    )
    assert reg_p2.status_code == 201
    par2_hdr = {"Authorization": f"Bearer {reg_p2.json()['access_token']}"}

    # Parent 1 owns be_minh -> 200
    be_minh_id = student["user"]["id"]
    assert (await test_client.get(f"/api/v1/parent/children/{be_minh_id}/dashboard", headers=par1_hdr)).status_code == 200
    # Parent 2 does NOT own be_minh -> 403 FORBIDDEN_NOT_LINKED_CHILD
    idor_res = await test_client.get(f"/api/v1/parent/children/{be_minh_id}/dashboard", headers=par2_hdr)
    assert idor_res.status_code == 403
    assert idor_res.json()["error"]["code"] == "FORBIDDEN_NOT_LINKED_CHILD"

    # 6-char invite code linking flow
    other_stu = await login_as(test_client, "gia_huy", "123456")
    other_stu_hdr = {"Authorization": f"Bearer {other_stu['access_token']}"}
    inv = await test_client.post("/api/v1/auth/student/invite-code", headers=other_stu_hdr)
    assert inv.status_code == 200
    code = inv.json()["invite_code"]
    assert len(code) == 6

    link_res = await test_client.post("/api/v1/parent/children/link", headers=par2_hdr, json={"invite_code": code})
    assert link_res.status_code == 200
    # Now Parent 2 can access gia_huy!
    gh_id = other_stu["user"]["id"]
    assert (await test_client.get(f"/api/v1/parent/children/{gh_id}/dashboard", headers=par2_hdr)).status_code == 200


@pytest.mark.asyncio
async def test_zero_friction_practice_and_3_layer_rewards(test_client):
    student = await login_as(test_client, "be_minh", "123456")
    parent = await login_as(test_client, "phuhuynh@qmath.vn", "123456")
    stu_hdr = {"Authorization": f"Bearer {student['access_token']}"}
    par_hdr = {"Authorization": f"Bearer {parent['access_token']}"}

    # 1. Learning map loads all 8 chapters
    mp = await test_client.get("/api/v1/learn/grade-5/map?textbook=CTST", headers=stu_hdr)
    assert mp.status_code == 200
    topics = mp.json()["topics"]
    assert len(topics) == 8
    first_lesson_id = topics[0]["lessons"][0]["id"]

    # 2. Start practice & verify answer_key_json is NOT leaked
    ps = await test_client.post(
        "/api/v1/practice/sessions/start",
        headers=stu_hdr,
        json={"lesson_id": first_lesson_id, "difficulty_tier": "basic"},
    )
    assert ps.status_code == 200
    pdata = ps.json()
    assert "answer_key_json" not in pdata["current_question"]

    # Submit a wrong answer -> zero-friction queue grows by 1 (no hearts deducted!)
    init_len = pdata["queue_length"]
    ans_res = await test_client.post(
        f"/api/v1/practice/sessions/{pdata['session_id']}/answer",
        headers=stu_hdr,
        json={
            "question_id": pdata["current_question"]["id"],
            "submitted_answer_json": {"selected_id": "ZZZ", "value": "9999999"},
            "time_spent_ms": 2000,
        },
    )
    assert ans_res.status_code == 200
    assert ans_res.json()["is_correct"] is False
    assert ans_res.json()["queue_length"] == init_len + 1

    # 3. Mascot shop buy & equip
    shop = await test_client.get("/api/v1/rewards/shop", headers=stu_hdr)
    assert shop.status_code == 200
    cheapest = sorted(shop.json()["items"], key=lambda x: x["price_stars"])[0]
    buy_res = await test_client.post(f"/api/v1/rewards/shop/{cheapest['id']}/buy", headers=stu_hdr)
    assert buy_res.status_code == 200

    # 4. Real-World Parent Reward redemption + Atomic Refund on Reject
    gifts = (await test_client.get("/api/v1/rewards/parent-gifts", headers=stu_hdr)).json()
    assert gifts["has_linked_parent"] is True
    target_gift = gifts["gifts"][0]
    balance_before = gifts["star_balance"]

    red = await test_client.post(
        f"/api/v1/rewards/parent-gifts/{target_gift['id']}/redeem",
        headers=stu_hdr,
        json={"student_note": "Con xin đổi kem ạ"},
    )
    assert red.status_code == 201
    assert red.json()["new_star_balance"] == balance_before - target_gift["star_cost"]

    # Parent rejects -> atomic star refund restores balance!
    res_rej = await test_client.post(
        f"/api/v1/parent/redemptions/{red.json()['id']}/resolve",
        headers=par_hdr,
        json={"decision": "reject", "parent_note": "Cuối tuần đổi nhé"},
    )
    assert res_rej.status_code == 200
    me_after = (await test_client.get("/api/v1/auth/me", headers=stu_hdr)).json()
    assert me_after["student_profile"]["star_balance"] == balance_before


@pytest.mark.asyncio
async def test_exam_ai_lock_and_post_exam_socratic_sse_and_admin_cms(test_client):
    student = await login_as(test_client, "minh_anh", "123456")
    admin = await login_as(test_client, "admin@qmath.vn", "admin123")
    stu_hdr = {"Authorization": f"Bearer {student['access_token']}"}
    adm_hdr = {"Authorization": f"Bearer {admin['access_token']}"}

    # 1. Start 15m exam
    tpls = (await test_client.get("/api/v1/exams/templates?tier=15m", headers=stu_hdr)).json()
    assert len(tpls) >= 1
    started = await test_client.post(
        "/api/v1/exams/sessions/start",
        headers=stu_hdr,
        json={"template_id": tpls[0]["id"]},
    )
    assert started.status_code == 201
    exam = started.json()
    assert exam["ai_tutor_locked"] is True
    first_q = exam["questions"][0]["question"]
    assert "answer_key_json" not in first_q

    # 2. Verify AI Tutor is strictly LOCKED (403) during active exam!
    locked_res = await test_client.post(
        "/api/v1/tutor/chat/stream",
        headers=stu_hdr,
        json={"question_id": first_q["id"], "message": "Giải hộ con"},
    )
    assert locked_res.status_code == 403
    assert locked_res.json()["error"]["code"] == "EXAM_LOCKED_TUTOR"

    # 3. Auto-save answer & flag
    save_res = await test_client.put(
        f"/api/v1/exams/sessions/{exam['session_id']}/answers/{first_q['id']}",
        headers=stu_hdr,
        json={"submitted_answer_json": {"selected_id": "A"}, "is_flagged": True, "time_spent_sec": 12},
    )
    assert save_res.status_code == 200
    assert save_res.json()["saved"] is True

    # 4. Submit exam -> AI Tutor unlocks!
    sub = await test_client.post(f"/api/v1/exams/sessions/{exam['session_id']}/submit", headers=stu_hdr)
    assert sub.status_code == 200
    assert sub.json()["ai_tutor_unlocked_for_review"] is True

    # 5. Call AI Tutor SSE Streaming in exam_review mode
    sse_res = await test_client.post(
        "/api/v1/tutor/chat/stream",
        headers=stu_hdr,
        json={
            "question_id": first_q["id"],
            "context_type": "exam_review",
            "exam_session_id": exam["session_id"],
            "message": "Pipo gợi ý giúp con bài này nhé!",
        },
    )
    assert sse_res.status_code == 200
    assert "event: meta" in sse_res.text
    assert "event: token" in sse_res.text
    assert "event: done" in sse_res.text

    # 6. Admin CMS procedural generator + publish + audit log check
    gen = await test_client.post(
        "/api/v1/admin/generator/procedural",
        headers=adm_hdr,
        json={"generator_key": "triangle_area", "difficulty_tier": "basic", "count": 2, "auto_publish": False},
    )
    assert gen.status_code == 201
    qid = gen.json()["question_ids"][0]
    pub = await test_client.post(
        f"/api/v1/admin/questions/{qid}/status",
        headers=adm_hdr,
        json={"status": "published"},
    )
    assert pub.status_code == 200
    logs = (await test_client.get("/api/v1/admin/audit-logs", headers=adm_hdr)).json()
    assert any(l["action"] == "question.status_change" for l in logs)
