from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_exercises(
    request: Request,
    db: Session,
):

    query = db.query(models.Exercises)

    exercises_all = query.all()
    exercises_all = (
        [new_data.to_dict() for new_data in exercises_all]
        if exercises_all
        else exercises_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_all": exercises_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswM0Bub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiY2ViYWI0ZjgwMDMzNGE4NmJjNmU2YzNjZTI5YjFkOTEiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMyIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiY2ViYWI0ZjgwMDMzNGE4NmJjNmU2YzNjZTI5YjFkOTEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODEyNDQzMjksICJleHBpcnlfdGltZSI6IDE3ODEyNDQzMjl9QiCP-4dvTFP6hsFhNHEk7CO83IU4Y4jjmmHnaVviY0FNiuZTW9z2m9TYwr7jKOfovAa-ZnrQar8BzDvzO8wXBQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_d7112720e5e646f78e6bc90b90d45188",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_exercise_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.ExerciseAttempts)

    exercise_attempts_all = query.all()
    exercise_attempts_all = (
        [new_data.to_dict() for new_data in exercise_attempts_all]
        if exercise_attempts_all
        else exercise_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercise_attempts_all": exercise_attempts_all},
    }
    return res


async def get_exercise_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExerciseAttempts)
    query = query.filter(and_(models.ExerciseAttempts.id == id))

    exercise_attempts_one = query.first()

    exercise_attempts_one = (
        (
            exercise_attempts_one.to_dict()
            if hasattr(exercise_attempts_one, "to_dict")
            else vars(exercise_attempts_one)
        )
        if exercise_attempts_one
        else exercise_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercise_attempts_one": exercise_attempts_one},
    }
    return res


async def post_exercise_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostExerciseAttempts,
):
    user_id: Union[int, float] = raw_data.user_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    user_answer: str = raw_data.user_answer
    is_correct: Union[int, float] = raw_data.is_correct
    ai_feedback: str = raw_data.ai_feedback
    xp_earned: Union[int, float] = raw_data.xp_earned
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "xp_earned": xp_earned,
        "is_correct": is_correct,
        "ai_feedback": ai_feedback,
        "exercise_id": exercise_id,
        "user_answer": user_answer,
        "created_at_dt": created_at_dt,
        "attempted_at_dt": attempted_at_dt,
        "time_taken_seconds": time_taken_seconds,
    }
    new_exercise_attempts = models.ExerciseAttempts(**record_to_be_added)
    db.add(new_exercise_attempts)
    db.commit()
    db.refresh(new_exercise_attempts)
    exercise_attempts_inserted_record = new_exercise_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "exercise_attempts_inserted_record": exercise_attempts_inserted_record
        },
    }
    return res


async def put_exercise_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExerciseAttemptsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    user_answer: str = raw_data.user_answer
    is_correct: Union[int, float] = raw_data.is_correct
    ai_feedback: str = raw_data.ai_feedback
    xp_earned: Union[int, float] = raw_data.xp_earned
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExerciseAttempts)
    query = query.filter(and_(models.ExerciseAttempts.id == id))
    exercise_attempts_edited_record = query.first()

    if exercise_attempts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "xp_earned": xp_earned,
            "is_correct": is_correct,
            "ai_feedback": ai_feedback,
            "exercise_id": exercise_id,
            "user_answer": user_answer,
            "created_at_dt": created_at_dt,
            "attempted_at_dt": attempted_at_dt,
            "time_taken_seconds": time_taken_seconds,
        }.items():
            setattr(exercise_attempts_edited_record, key, value)

        db.commit()

        db.refresh(exercise_attempts_edited_record)

        exercise_attempts_edited_record = (
            exercise_attempts_edited_record.to_dict()
            if hasattr(exercise_attempts_edited_record, "to_dict")
            else vars(exercise_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercise_attempts_edited_record": exercise_attempts_edited_record},
    }
    return res


async def get_user_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.UserStats)

    user_stats_all = query.all()
    user_stats_all = (
        [new_data.to_dict() for new_data in user_stats_all]
        if user_stats_all
        else user_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_all": user_stats_all},
    }
    return res


async def get_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))

    user_stats_one = query.first()

    user_stats_one = (
        (
            user_stats_one.to_dict()
            if hasattr(user_stats_one, "to_dict")
            else vars(user_stats_one)
        )
        if user_stats_one
        else user_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_one": user_stats_one},
    }
    return res


async def post_user_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserStats,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    total_xp: Union[int, float] = raw_data.total_xp
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_xp": total_xp,
        "created_at_dt": created_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_active_date_dt": last_active_date_dt,
    }
    new_user_stats = models.UserStats(**record_to_be_added)
    db.add(new_user_stats)
    db.commit()
    db.refresh(new_user_stats)
    user_stats_inserted_record = new_user_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_inserted_record": user_stats_inserted_record},
    }
    return res


async def put_user_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    total_xp: Union[int, float] = raw_data.total_xp
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))
    user_stats_edited_record = query.first()

    if user_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_xp": total_xp,
            "created_at_dt": created_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_active_date_dt": last_active_date_dt,
        }.items():
            setattr(user_stats_edited_record, key, value)

        db.commit()

        db.refresh(user_stats_edited_record)

        user_stats_edited_record = (
            user_stats_edited_record.to_dict()
            if hasattr(user_stats_edited_record, "to_dict")
            else vars(user_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_edited_record": user_stats_edited_record},
    }
    return res


async def delete_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_stats_deleted = record_to_delete.to_dict()
    else:
        user_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_deleted": user_stats_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    google_id: str = raw_data.google_id
    name: str = raw_data.name
    avatar_url: str = raw_data.avatar_url
    skill_level: str = raw_data.skill_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "google_id": google_id,
        "avatar_url": avatar_url,
        "skill_level": skill_level,
        "created_at_dt": created_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    google_id: str = raw_data.google_id
    name: str = raw_data.name
    avatar_url: str = raw_data.avatar_url
    skill_level: str = raw_data.skill_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "google_id": google_id,
            "avatar_url": avatar_url,
            "skill_level": skill_level,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_exercise_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExerciseAttempts)
    query = query.filter(and_(models.ExerciseAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        exercise_attempts_deleted = record_to_delete.to_dict()
    else:
        exercise_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercise_attempts_deleted": exercise_attempts_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    badge_icon_url: str = raw_data.badge_icon_url
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_name": badge_name,
        "earned_at_dt": earned_at_dt,
        "created_at_dt": created_at_dt,
        "badge_icon_url": badge_icon_url,
        "badge_description": badge_description,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    badge_icon_url: str = raw_data.badge_icon_url
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_name": badge_name,
            "earned_at_dt": earned_at_dt,
            "created_at_dt": created_at_dt,
            "badge_icon_url": badge_icon_url,
            "badge_description": badge_description,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def get_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))

    exercises_one = query.first()

    exercises_one = (
        (
            exercises_one.to_dict()
            if hasattr(exercises_one, "to_dict")
            else vars(exercises_one)
        )
        if exercises_one
        else exercises_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_one": exercises_one},
    }
    return res


async def post_exercises(
    request: Request,
    db: Session,
    raw_data: schemas.PostExercises,
):
    type: str = raw_data.type
    topic: str = raw_data.topic
    difficulty: Union[int, float] = raw_data.difficulty
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "topic": topic,
        "options": options,
        "difficulty": difficulty,
        "explanation": explanation,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "correct_answer": correct_answer,
        "challenge_date_dt": challenge_date_dt,
        "is_daily_challenge": is_daily_challenge,
    }
    new_exercises = models.Exercises(**record_to_be_added)
    db.add(new_exercises)
    db.commit()
    db.refresh(new_exercises)
    exercises_inserted_record = new_exercises.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_inserted_record": exercises_inserted_record},
    }
    return res


async def put_exercises_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExercisesId,
):
    id: str = raw_data.id
    type: str = raw_data.type
    topic: str = raw_data.topic
    difficulty: Union[int, float] = raw_data.difficulty
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))
    exercises_edited_record = query.first()

    if exercises_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "topic": topic,
            "options": options,
            "difficulty": difficulty,
            "explanation": explanation,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "correct_answer": correct_answer,
            "challenge_date_dt": challenge_date_dt,
            "is_daily_challenge": is_daily_challenge,
        }.items():
            setattr(exercises_edited_record, key, value)

        db.commit()

        db.refresh(exercises_edited_record)

        exercises_edited_record = (
            exercises_edited_record.to_dict()
            if hasattr(exercises_edited_record, "to_dict")
            else vars(exercises_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_edited_record": exercises_edited_record},
    }
    return res


async def delete_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exercises)
    query = query.filter(and_(models.Exercises.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        exercises_deleted = record_to_delete.to_dict()
    else:
        exercises_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exercises_deleted": exercises_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9SMe-KUcKrzirz-bH6dhdLI79LzH8jdjy_qu2rStTes="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9SMe-KUcKrzirz-bH6dhdLI79LzH8jdjy_qu2rStTes="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """9SMe-KUcKrzirz-bH6dhdLI79LzH8jdjy_qu2rStTes=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
