"""3-Layer Rewards API: Stars & Mascot Shop, Daily Quests & Chests, Badges, Weekly Leaderboard, Parent Real-World Gifts."""
from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.exceptions import QMathError
from app.core.security import utc_now
from app.db.session import get_db
from app.models.gamification import (
    Badge,
    DailyQuest,
    ParentReward,
    RewardRedemption,
    ShopItem,
    StarTransaction,
    UserBadge,
    UserInventory,
)
from app.models.user import ParentStudentLink, StudentProfile, User
from app.services.gamification import (
    award_xp_and_stars,
    ensure_daily_quests,
    get_or_create_student_profile,
    spend_stars,
)

router = APIRouter(prefix="/rewards", tags=["Gamification & 3-Layer Rewards"])


class RedeemGiftIn(BaseModel):
    student_note: Optional[str] = Field(default=None, max_length=250)


@router.get("/summary")
async def get_rewards_summary(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    prof = await get_or_create_student_profile(db, user.id)
    quests = await ensure_daily_quests(db, user.id)
    await db.commit()

    item_ids = [
        x for x in [prof.equipped_hat_id, prof.equipped_glasses_id, prof.equipped_outfit_id, prof.equipped_frame_id] if x
    ]
    equipped_keys = {}
    if item_ids:
        res = await db.execute(select(ShopItem).where(ShopItem.id.in_(item_ids)))
        for it in res.scalars().all():
            equipped_keys[it.slot] = it.svg_asset_key

    return {
        "total_xp": prof.total_xp,
        "weekly_xp": prof.weekly_xp,
        "level": prof.level,
        "xp_to_next_level": (prof.level * 100) - prof.total_xp,
        "star_balance": prof.star_balance,
        "current_streak": prof.current_streak,
        "longest_streak": prof.longest_streak,
        "equipped": equipped_keys,
        "daily_quests": [
            {
                "id": q.id,
                "quest_type": q.quest_type,
                "title": q.title,
                "target_value": q.target_value,
                "current_value": q.current_value,
                "reward_stars": q.reward_stars,
                "reward_xp": q.reward_xp,
                "is_completed": q.current_value >= q.target_value,
                "chest_claimed": q.chest_claimed,
            }
            for q in quests
        ],
    }


@router.post("/quests/{quest_id}/claim")
async def claim_quest_chest(
    quest_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(DailyQuest).where(DailyQuest.id == quest_id, DailyQuest.user_id == user.id)
    )
    quest = res.scalar_one_or_none()
    if not quest:
        raise QMathError("QUEST_NOT_FOUND", "Không tìm thấy nhiệm vụ này.", 404)
    if quest.current_value < quest.target_value:
        raise QMathError("QUEST_NOT_READY", "Con hãy hoàn thành đủ mục tiêu rồi mới mở Rương nhé!", 400)
    if quest.chest_claimed:
        raise QMathError("QUEST_ALREADY_CLAIMED", "Con đã mở Rương Kho Báu của nhiệm vụ này rồi!", 400)

    quest.chest_claimed = True
    quest.claimed_at = utc_now()
    prof = await award_xp_and_stars(
        db,
        user_id=user.id,
        xp=quest.reward_xp,
        stars=quest.reward_stars,
        source="quest_chest",
        reference_id=quest.id,
        note=f"Mở Rương Kho Báu: {quest.title}",
    )
    await db.commit()
    return {
        "message": f"Chúc mừng! Con nhận được +{quest.reward_stars} Sao Vàng và +{quest.reward_xp} XP từ Rương Kho Báu!",
        "reward_stars": quest.reward_stars,
        "reward_xp": quest.reward_xp,
        "new_star_balance": prof.star_balance,
        "new_total_xp": prof.total_xp,
    }


@router.get("/shop")
async def list_mascot_shop(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    prof = await get_or_create_student_profile(db, user.id)
    items_res = await db.execute(select(ShopItem).where(ShopItem.is_active == True).order_by(ShopItem.slot, ShopItem.price_stars))
    inv_res = await db.execute(select(UserInventory.shop_item_id).where(UserInventory.user_id == user.id))
    owned_ids = set(inv_res.scalars().all())
    equipped_ids = {prof.equipped_hat_id, prof.equipped_glasses_id, prof.equipped_outfit_id, prof.equipped_frame_id}

    return {
        "star_balance": prof.star_balance,
        "items": [
            {
                "id": it.id,
                "code": it.code,
                "name": it.name,
                "description": it.description,
                "slot": it.slot,
                "price_stars": it.price_stars,
                "svg_asset_key": it.svg_asset_key,
                "rarity": it.rarity,
                "owned": it.id in owned_ids,
                "equipped": it.id in equipped_ids,
            }
            for it in items_res.scalars().all()
        ],
    }


@router.post("/shop/{item_id}/buy")
async def buy_shop_item(
    item_id: int,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(ShopItem).where(ShopItem.id == item_id, ShopItem.is_active == True))
    item = res.scalar_one_or_none()
    if not item:
        raise QMathError("ITEM_NOT_FOUND", "Không tìm thấy trang bị này trong cửa hàng.", 404)

    inv_res = await db.execute(
        select(UserInventory).where(UserInventory.user_id == user.id, UserInventory.shop_item_id == item.id)
    )
    if inv_res.scalar_one_or_none():
        raise QMathError("ITEM_ALREADY_OWNED", "Con đã sở hữu trang bị này rồi!", 400)

    prof = await spend_stars(
        db,
        user_id=user.id,
        amount=item.price_stars,
        source="shop_purchase",
        reference_id=str(item.id),
        note=f"Mua trang bị Gấu Trúc Pipo: {item.name}",
    )
    db.add(UserInventory(user_id=user.id, shop_item_id=item.id))
    # Auto-equip freshly purchased item!
    if item.slot == "hat":
        prof.equipped_hat_id = item.id
    elif item.slot == "glasses":
        prof.equipped_glasses_id = item.id
    elif item.slot == "outfit":
        prof.equipped_outfit_id = item.id
    elif item.slot == "frame":
        prof.equipped_frame_id = item.id

    await db.commit()
    return {
        "message": f"Tuyệt vời! Gấu Trúc Pipo đã mặc ngay {item.name}!",
        "new_star_balance": prof.star_balance,
        "equipped_slot": item.slot,
        "svg_asset_key": item.svg_asset_key,
    }


@router.post("/shop/{item_id}/equip")
async def toggle_equip_shop_item(
    item_id: int,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    inv_res = await db.execute(
        select(UserInventory).where(UserInventory.user_id == user.id, UserInventory.shop_item_id == item_id)
    )
    if not inv_res.scalar_one_or_none():
        raise QMathError("ITEM_NOT_OWNED", "Con cần mua trang bị này trước khi mặc nhé!", 400)

    item_res = await db.execute(select(ShopItem).where(ShopItem.id == item_id))
    item = item_res.scalar_one()
    prof = await get_or_create_student_profile(db, user.id)

    slot_attr = f"equipped_{item.slot}_id"
    currently = getattr(prof, slot_attr)
    if currently == item.id:
        setattr(prof, slot_attr, None)
        equipped = False
    else:
        setattr(prof, slot_attr, item.id)
        equipped = True

    await db.commit()
    return {"item_id": item.id, "slot": item.slot, "equipped": equipped}


@router.get("/badges")
async def list_badges(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    b_res = await db.execute(select(Badge).order_by(Badge.id))
    ub_res = await db.execute(select(UserBadge).where(UserBadge.user_id == user.id))
    earned_map = {ub.badge_id: ub.earned_at for ub in ub_res.scalars().all()}

    return [
        {
            "id": b.id,
            "code": b.code,
            "name": b.name,
            "description": b.description,
            "icon_key": b.icon_key,
            "category": b.category,
            "reward_stars": b.reward_stars,
            "earned": b.id in earned_map,
            "earned_at": earned_map.get(b.id),
        }
        for b in b_res.scalars().all()
    ]


@router.get("/leaderboard/weekly")
async def get_weekly_leaderboard(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(StudentProfile, User)
        .join(User, User.id == StudentProfile.user_id)
        .where(User.is_active == True, User.role == "student")
        .order_by(desc(StudentProfile.weekly_xp), desc(StudentProfile.total_xp))
        .limit(20)
    )
    rows = res.all()

    frame_ids = [p.equipped_frame_id for p, _ in rows if p.equipped_frame_id]
    frame_map = {}
    if frame_ids:
        fres = await db.execute(select(ShopItem).where(ShopItem.id.in_(frame_ids)))
        for f in fres.scalars().all():
            frame_map[f.id] = f.svg_asset_key

    entries = []
    my_rank = None
    for idx, (prof, u) in enumerate(rows, start=1):
        is_me = u.id == user.id
        if is_me:
            my_rank = idx
        entries.append(
            {
                "rank": idx,
                "student_id": u.id,
                "display_name": u.full_name,
                "level": prof.level,
                "weekly_xp": prof.weekly_xp,
                "current_streak": prof.current_streak,
                "frame_key": frame_map.get(prof.equipped_frame_id),
                "is_me": is_me,
            }
        )

    return {"my_rank": my_rank, "entries": entries}


@router.get("/parent-gifts")
async def list_parent_real_world_gifts(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    prof = await get_or_create_student_profile(db, user.id)
    link_res = await db.execute(
        select(ParentStudentLink.parent_id).where(
            ParentStudentLink.student_id == user.id,
            ParentStudentLink.status == "active",
        )
    )
    parent_ids = [pid for pid in link_res.scalars().all() if pid]

    gifts = []
    if parent_ids:
        g_res = await db.execute(
            select(ParentReward)
            .where(
                ParentReward.parent_id.in_(parent_ids),
                ParentReward.is_active == True,
                or_(ParentReward.student_id == None, ParentReward.student_id == user.id),
            )
            .order_by(ParentReward.star_cost)
        )
        for g in g_res.scalars().all():
            gifts.append(
                {
                    "id": g.id,
                    "title": g.title,
                    "description": g.description,
                    "icon": g.icon,
                    "star_cost": g.star_cost,
                    "can_afford": prof.star_balance >= g.star_cost,
                }
            )

    red_res = await db.execute(
        select(RewardRedemption)
        .where(RewardRedemption.student_id == user.id)
        .order_by(desc(RewardRedemption.requested_at))
        .limit(20)
    )
    redemptions = [
        {
            "id": r.id,
            "reward_title": r.reward_title_snapshot,
            "stars_spent": r.stars_spent,
            "status": r.status,
            "student_note": r.student_note,
            "parent_note": r.parent_note,
            "requested_at": r.requested_at,
            "resolved_at": r.resolved_at,
        }
        for r in red_res.scalars().all()
    ]

    return {
        "has_linked_parent": len(parent_ids) > 0,
        "star_balance": prof.star_balance,
        "gifts": gifts,
        "redemptions": redemptions,
    }


@router.post("/parent-gifts/{reward_id}/redeem", status_code=201)
async def redeem_parent_gift(
    reward_id: str,
    payload: RedeemGiftIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    link_res = await db.execute(
        select(ParentStudentLink.parent_id).where(
            ParentStudentLink.student_id == user.id,
            ParentStudentLink.status == "active",
        )
    )
    parent_ids = set(pid for pid in link_res.scalars().all() if pid)

    g_res = await db.execute(
        select(ParentReward).where(ParentReward.id == reward_id, ParentReward.is_active == True)
    )
    reward = g_res.scalar_one_or_none()
    if not reward or reward.parent_id not in parent_ids:
        raise QMathError("REWARD_NOT_FOUND", "Không tìm thấy phần quà này từ Phụ huynh của con.", 404)
    if reward.student_id and reward.student_id != user.id:
        raise QMathError("REWARD_NOT_FOR_STUDENT", "Phần quà này không áp dụng cho tài khoản của con.", 403)

    prof = await spend_stars(
        db,
        user_id=user.id,
        amount=reward.star_cost,
        source="reward_redeem",
        reference_id=reward.id,
        note=f"Yêu cầu đổi quà thực tế: {reward.title}",
    )
    redemption = RewardRedemption(
        parent_reward_id=reward.id,
        student_id=user.id,
        parent_id=reward.parent_id,
        reward_title_snapshot=reward.title,
        stars_spent=reward.star_cost,
        status="pending",
        student_note=payload.student_note,
    )
    db.add(redemption)
    await db.commit()

    return {
        "id": redemption.id,
        "status": redemption.status,
        "new_star_balance": prof.star_balance,
        "message": f"Đã gửi yêu cầu đổi '{reward.title}' tới Ba/Mẹ! Chờ Ba/Mẹ xác nhận trao quà nhé!",
    }
