from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    user_id: int
    badge_name: str
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    earned_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    user_id: int
    badge_name: str
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    earned_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExerciseAttempts(BaseModel):
    user_id: int
    exercise_id: int
    user_answer: Optional[str]=None
    is_correct: int
    ai_feedback: Optional[str]=None
    xp_earned: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadExerciseAttempts(BaseModel):
    user_id: int
    exercise_id: int
    user_answer: Optional[str]=None
    is_correct: int
    ai_feedback: Optional[str]=None
    xp_earned: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Exercises(BaseModel):
    type: str
    topic: str
    difficulty: int
    question_text: str
    options: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    is_daily_challenge: int
    challenge_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadExercises(BaseModel):
    type: str
    topic: str
    difficulty: int
    question_text: str
    options: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    is_daily_challenge: int
    challenge_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    google_id: Optional[str]=None
    name: Optional[str]=None
    avatar_url: Optional[str]=None
    skill_level: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    google_id: Optional[str]=None
    name: Optional[str]=None
    avatar_url: Optional[str]=None
    skill_level: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserStats(BaseModel):
    user_id: int
    current_streak: int
    longest_streak: int
    total_xp: int
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserStats(BaseModel):
    user_id: int
    current_streak: int
    longest_streak: int
    total_xp: int
    last_active_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostExerciseAttempts(BaseModel):
    user_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    user_answer: Optional[str]=None
    is_correct: Union[int, float] = Field(...)
    ai_feedback: Optional[str]=None
    xp_earned: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExerciseAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    exercise_id: Union[int, float] = Field(...)
    user_answer: Optional[str]=None
    is_correct: Union[int, float] = Field(...)
    ai_feedback: Optional[str]=None
    xp_earned: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    attempted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserStats(BaseModel):
    user_id: Union[int, float] = Field(...)
    current_streak: Union[int, float] = Field(...)
    longest_streak: Union[int, float] = Field(...)
    total_xp: Union[int, float] = Field(...)
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    current_streak: Union[int, float] = Field(...)
    longest_streak: Union[int, float] = Field(...)
    total_xp: Union[int, float] = Field(...)
    last_active_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    google_id: Optional[str]=None
    name: Optional[str]=None
    avatar_url: Optional[str]=None
    skill_level: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    google_id: Optional[str]=None
    name: Optional[str]=None
    avatar_url: Optional[str]=None
    skill_level: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    user_id: Union[int, float] = Field(...)
    badge_name: str = Field(..., max_length=50)
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    earned_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    badge_name: str = Field(..., max_length=50)
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    earned_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExercises(BaseModel):
    type: str = Field(..., max_length=20)
    topic: str = Field(..., max_length=50)
    difficulty: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    is_daily_challenge: Union[int, float] = Field(...)
    challenge_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExercisesId(BaseModel):
    id: str = Field(..., max_length=100)
    type: str = Field(..., max_length=20)
    topic: str = Field(..., max_length=50)
    difficulty: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    is_daily_challenge: Union[int, float] = Field(...)
    challenge_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetExerciseAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_exercise_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExerciseAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_exercise_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExercisesIdQueryParams(BaseModel):
    """Query parameter validation for get_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExercisesIdQueryParams(BaseModel):
    """Query parameter validation for delete_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
