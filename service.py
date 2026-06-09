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


async def post_rides(
    request: Request,
    db: Session,
    raw_data: schemas.PostRides,
):
    passenger_id: Union[int, float] = raw_data.passenger_id
    driver_id: Union[int, float] = raw_data.driver_id
    pickup_address: str = raw_data.pickup_address
    pickup_lat: float = raw_data.pickup_lat
    pickup_lng: float = raw_data.pickup_lng
    drop_address: str = raw_data.drop_address
    drop_lat: float = raw_data.drop_lat
    drop_lng: float = raw_data.drop_lng
    ride_type: str = raw_data.ride_type
    fare_amount: float = raw_data.fare_amount
    surge_multiplier: float = raw_data.surge_multiplier
    payment_mode: str = raw_data.payment_mode
    payment_status: str = raw_data.payment_status
    status: str = raw_data.status
    is_intercity: Union[int, float] = raw_data.is_intercity
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    pickup_at_dt: str = convert_to_datetime(raw_data.pickup_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    cancellation_reason: str = raw_data.cancellation_reason
    distance_km: float = raw_data.distance_km
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "drop_lat": drop_lat,
        "drop_lng": drop_lng,
        "driver_id": driver_id,
        "ride_type": ride_type,
        "pickup_lat": pickup_lat,
        "pickup_lng": pickup_lng,
        "distance_km": distance_km,
        "fare_amount": fare_amount,
        "drop_address": drop_address,
        "is_intercity": is_intercity,
        "passenger_id": passenger_id,
        "payment_mode": payment_mode,
        "pickup_at_dt": pickup_at_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "accepted_at_dt": accepted_at_dt,
        "payment_status": payment_status,
        "pickup_address": pickup_address,
        "cancelled_at_dt": cancelled_at_dt,
        "completed_at_dt": completed_at_dt,
        "scheduled_at_dt": scheduled_at_dt,
        "surge_multiplier": surge_multiplier,
        "cancellation_reason": cancellation_reason,
    }
    new_rides = models.Rides(**record_to_be_added)
    db.add(new_rides)
    db.commit()
    db.refresh(new_rides)
    rides_inserted_record = new_rides.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_inserted_record": rides_inserted_record},
    }
    return res


async def put_rides_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRidesId,
):
    id: str = raw_data.id
    passenger_id: Union[int, float] = raw_data.passenger_id
    driver_id: Union[int, float] = raw_data.driver_id
    pickup_address: str = raw_data.pickup_address
    pickup_lat: float = raw_data.pickup_lat
    pickup_lng: float = raw_data.pickup_lng
    drop_address: str = raw_data.drop_address
    drop_lat: float = raw_data.drop_lat
    drop_lng: float = raw_data.drop_lng
    ride_type: str = raw_data.ride_type
    fare_amount: float = raw_data.fare_amount
    surge_multiplier: float = raw_data.surge_multiplier
    payment_mode: str = raw_data.payment_mode
    payment_status: str = raw_data.payment_status
    status: str = raw_data.status
    is_intercity: Union[int, float] = raw_data.is_intercity
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    pickup_at_dt: str = convert_to_datetime(raw_data.pickup_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    cancellation_reason: str = raw_data.cancellation_reason
    distance_km: float = raw_data.distance_km
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))
    rides_edited_record = query.first()

    if rides_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "drop_lat": drop_lat,
            "drop_lng": drop_lng,
            "driver_id": driver_id,
            "ride_type": ride_type,
            "pickup_lat": pickup_lat,
            "pickup_lng": pickup_lng,
            "distance_km": distance_km,
            "fare_amount": fare_amount,
            "drop_address": drop_address,
            "is_intercity": is_intercity,
            "passenger_id": passenger_id,
            "payment_mode": payment_mode,
            "pickup_at_dt": pickup_at_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "accepted_at_dt": accepted_at_dt,
            "payment_status": payment_status,
            "pickup_address": pickup_address,
            "cancelled_at_dt": cancelled_at_dt,
            "completed_at_dt": completed_at_dt,
            "scheduled_at_dt": scheduled_at_dt,
            "surge_multiplier": surge_multiplier,
            "cancellation_reason": cancellation_reason,
        }.items():
            setattr(rides_edited_record, key, value)

        db.commit()

        db.refresh(rides_edited_record)

        rides_edited_record = (
            rides_edited_record.to_dict()
            if hasattr(rides_edited_record, "to_dict")
            else vars(rides_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_edited_record": rides_edited_record},
    }
    return res


async def get_wallet_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.WalletTransactions)

    wallet_transactions_all = query.all()
    wallet_transactions_all = (
        [new_data.to_dict() for new_data in wallet_transactions_all]
        if wallet_transactions_all
        else wallet_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_all": wallet_transactions_all},
    }
    return res


async def get_ride_tracking(
    request: Request,
    db: Session,
):

    query = db.query(models.RideTracking)

    ride_tracking_all = query.all()
    ride_tracking_all = (
        [new_data.to_dict() for new_data in ride_tracking_all]
        if ride_tracking_all
        else ride_tracking_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_all": ride_tracking_all},
    }
    return res


async def get_ride_tracking_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideTracking)
    query = query.filter(and_(models.RideTracking.id == id))

    ride_tracking_one = query.first()

    ride_tracking_one = (
        (
            ride_tracking_one.to_dict()
            if hasattr(ride_tracking_one, "to_dict")
            else vars(ride_tracking_one)
        )
        if ride_tracking_one
        else ride_tracking_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_one": ride_tracking_one},
    }
    return res


async def get_driver_earnings(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverEarnings)

    driver_earnings_all = query.all()
    driver_earnings_all = (
        [new_data.to_dict() for new_data in driver_earnings_all]
        if driver_earnings_all
        else driver_earnings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_all": driver_earnings_all},
    }
    return res


async def get_fare_rules(
    request: Request,
    db: Session,
):

    query = db.query(models.FareRules)

    fare_rules_all = query.all()
    fare_rules_all = (
        [new_data.to_dict() for new_data in fare_rules_all]
        if fare_rules_all
        else fare_rules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_rules_all": fare_rules_all},
    }
    return res


async def get_promotions(
    request: Request,
    db: Session,
):

    query = db.query(models.Promotions)

    promotions_all = query.all()
    promotions_all = (
        [new_data.to_dict() for new_data in promotions_all]
        if promotions_all
        else promotions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_all": promotions_all},
    }
    return res


async def get_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    promotions_one = query.first()

    promotions_one = (
        (
            promotions_one.to_dict()
            if hasattr(promotions_one, "to_dict")
            else vars(promotions_one)
        )
        if promotions_one
        else promotions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_one": promotions_one},
    }
    return res


async def post_promotions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromotions,
):
    promo_code: str = raw_data.promo_code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_discount: float = raw_data.max_discount
    min_fare: float = raw_data.min_fare
    festival_name: str = raw_data.festival_name
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    usage_limit: Union[int, float] = raw_data.usage_limit
    times_used: Union[int, float] = raw_data.times_used
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "min_fare": min_fare,
        "is_active": is_active,
        "promo_code": promo_code,
        "times_used": times_used,
        "description": description,
        "usage_limit": usage_limit,
        "max_discount": max_discount,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "festival_name": festival_name,
        "valid_from_dt": valid_from_dt,
        "discount_value": discount_value,
        "valid_until_dt": valid_until_dt,
    }
    new_promotions = models.Promotions(**record_to_be_added)
    db.add(new_promotions)
    db.commit()
    db.refresh(new_promotions)
    promotions_inserted_record = new_promotions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_inserted_record": promotions_inserted_record},
    }
    return res


async def get_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))

    wallet_transactions_one = query.first()

    wallet_transactions_one = (
        (
            wallet_transactions_one.to_dict()
            if hasattr(wallet_transactions_one, "to_dict")
            else vars(wallet_transactions_one)
        )
        if wallet_transactions_one
        else wallet_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_one": wallet_transactions_one},
    }
    return res


async def post_wallet_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWalletTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    description: str = raw_data.description
    reference_id: Union[int, float] = raw_data.reference_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "user_id": user_id,
        "description": description,
        "reference_id": reference_id,
        "created_at_dt": created_at_dt,
        "transaction_type": transaction_type,
    }
    new_wallet_transactions = models.WalletTransactions(**record_to_be_added)
    db.add(new_wallet_transactions)
    db.commit()
    db.refresh(new_wallet_transactions)
    wallet_transactions_inserted_record = new_wallet_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_transactions_inserted_record": wallet_transactions_inserted_record
        },
    }
    return res


async def put_wallet_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalletTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    description: str = raw_data.description
    reference_id: Union[int, float] = raw_data.reference_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))
    wallet_transactions_edited_record = query.first()

    if wallet_transactions_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "user_id": user_id,
            "description": description,
            "reference_id": reference_id,
            "created_at_dt": created_at_dt,
            "transaction_type": transaction_type,
        }.items():
            setattr(wallet_transactions_edited_record, key, value)

        db.commit()

        db.refresh(wallet_transactions_edited_record)

        wallet_transactions_edited_record = (
            wallet_transactions_edited_record.to_dict()
            if hasattr(wallet_transactions_edited_record, "to_dict")
            else vars(wallet_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_transactions_edited_record": wallet_transactions_edited_record
        },
    }
    return res


async def delete_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wallet_transactions_deleted = record_to_delete.to_dict()
    else:
        wallet_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_deleted": wallet_transactions_deleted},
    }
    return res


async def get_rides(
    request: Request,
    db: Session,
):

    query = db.query(models.Rides)

    rides_all = query.all()
    rides_all = (
        [new_data.to_dict() for new_data in rides_all] if rides_all else rides_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_all": rides_all},
    }
    return res


async def get_driver_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))

    driver_earnings_one = query.first()

    driver_earnings_one = (
        (
            driver_earnings_one.to_dict()
            if hasattr(driver_earnings_one, "to_dict")
            else vars(driver_earnings_one)
        )
        if driver_earnings_one
        else driver_earnings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_one": driver_earnings_one},
    }
    return res


async def post_driver_earnings(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverEarnings,
):
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_amount: float = raw_data.gross_amount
    commission_amount: float = raw_data.commission_amount
    net_amount: float = raw_data.net_amount
    earning_date: str = convert_to_datetime(raw_data.earning_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "driver_id": driver_id,
        "net_amount": net_amount,
        "earning_date": earning_date,
        "gross_amount": gross_amount,
        "created_at_dt": created_at_dt,
        "commission_amount": commission_amount,
    }
    new_driver_earnings = models.DriverEarnings(**record_to_be_added)
    db.add(new_driver_earnings)
    db.commit()
    db.refresh(new_driver_earnings)
    driver_earnings_inserted_record = new_driver_earnings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_inserted_record": driver_earnings_inserted_record},
    }
    return res


async def put_driver_earnings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverEarningsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_amount: float = raw_data.gross_amount
    commission_amount: float = raw_data.commission_amount
    net_amount: float = raw_data.net_amount
    earning_date: str = convert_to_datetime(raw_data.earning_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))
    driver_earnings_edited_record = query.first()

    if driver_earnings_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "driver_id": driver_id,
            "net_amount": net_amount,
            "earning_date": earning_date,
            "gross_amount": gross_amount,
            "created_at_dt": created_at_dt,
            "commission_amount": commission_amount,
        }.items():
            setattr(driver_earnings_edited_record, key, value)

        db.commit()

        db.refresh(driver_earnings_edited_record)

        driver_earnings_edited_record = (
            driver_earnings_edited_record.to_dict()
            if hasattr(driver_earnings_edited_record, "to_dict")
            else vars(driver_earnings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_edited_record": driver_earnings_edited_record},
    }
    return res


async def delete_driver_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_earnings_deleted = record_to_delete.to_dict()
    else:
        driver_earnings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_deleted": driver_earnings_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_fare_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FareRules)
    query = query.filter(and_(models.FareRules.id == id))

    fare_rules_one = query.first()

    fare_rules_one = (
        (
            fare_rules_one.to_dict()
            if hasattr(fare_rules_one, "to_dict")
            else vars(fare_rules_one)
        )
        if fare_rules_one
        else fare_rules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_rules_one": fare_rules_one},
    }
    return res


async def post_fare_rules(
    request: Request,
    db: Session,
    raw_data: schemas.PostFareRules,
):
    ride_type: str = raw_data.ride_type
    origin_city: str = raw_data.origin_city
    destination_city: str = raw_data.destination_city
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    surge_multiplier: float = raw_data.surge_multiplier
    is_intercity: Union[int, float] = raw_data.is_intercity
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "base_fare": base_fare,
        "is_active": is_active,
        "ride_type": ride_type,
        "origin_city": origin_city,
        "per_km_rate": per_km_rate,
        "is_intercity": is_intercity,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "destination_city": destination_city,
        "surge_multiplier": surge_multiplier,
    }
    new_fare_rules = models.FareRules(**record_to_be_added)
    db.add(new_fare_rules)
    db.commit()
    db.refresh(new_fare_rules)
    fare_rules_inserted_record = new_fare_rules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_rules_inserted_record": fare_rules_inserted_record},
    }
    return res


async def put_fare_rules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFareRulesId,
):
    id: str = raw_data.id
    ride_type: str = raw_data.ride_type
    origin_city: str = raw_data.origin_city
    destination_city: str = raw_data.destination_city
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    surge_multiplier: float = raw_data.surge_multiplier
    is_intercity: Union[int, float] = raw_data.is_intercity
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FareRules)
    query = query.filter(and_(models.FareRules.id == id))
    fare_rules_edited_record = query.first()

    if fare_rules_edited_record:
        for key, value in {
            "id": id,
            "base_fare": base_fare,
            "is_active": is_active,
            "ride_type": ride_type,
            "origin_city": origin_city,
            "per_km_rate": per_km_rate,
            "is_intercity": is_intercity,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "destination_city": destination_city,
            "surge_multiplier": surge_multiplier,
        }.items():
            setattr(fare_rules_edited_record, key, value)

        db.commit()

        db.refresh(fare_rules_edited_record)

        fare_rules_edited_record = (
            fare_rules_edited_record.to_dict()
            if hasattr(fare_rules_edited_record, "to_dict")
            else vars(fare_rules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_rules_edited_record": fare_rules_edited_record},
    }
    return res


async def delete_fare_rules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FareRules)
    query = query.filter(and_(models.FareRules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fare_rules_deleted = record_to_delete.to_dict()
    else:
        fare_rules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_rules_deleted": fare_rules_deleted},
    }
    return res


async def post_ride_tracking(
    request: Request,
    db: Session,
    raw_data: schemas.PostRideTracking,
):
    ride_id: Union[int, float] = raw_data.ride_id
    driver_lat: float = raw_data.driver_lat
    driver_lng: float = raw_data.driver_lng
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "driver_lat": driver_lat,
        "driver_lng": driver_lng,
        "recorded_at_dt": recorded_at_dt,
    }
    new_ride_tracking = models.RideTracking(**record_to_be_added)
    db.add(new_ride_tracking)
    db.commit()
    db.refresh(new_ride_tracking)
    ride_tracking_inserted_record = new_ride_tracking.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_inserted_record": ride_tracking_inserted_record},
    }
    return res


async def put_ride_tracking_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRideTrackingId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    driver_lat: float = raw_data.driver_lat
    driver_lng: float = raw_data.driver_lng
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.RideTracking)
    query = query.filter(and_(models.RideTracking.id == id))
    ride_tracking_edited_record = query.first()

    if ride_tracking_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "driver_lat": driver_lat,
            "driver_lng": driver_lng,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(ride_tracking_edited_record, key, value)

        db.commit()

        db.refresh(ride_tracking_edited_record)

        ride_tracking_edited_record = (
            ride_tracking_edited_record.to_dict()
            if hasattr(ride_tracking_edited_record, "to_dict")
            else vars(ride_tracking_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_edited_record": ride_tracking_edited_record},
    }
    return res


async def delete_ride_tracking_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideTracking)
    query = query.filter(and_(models.RideTracking.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ride_tracking_deleted = record_to_delete.to_dict()
    else:
        ride_tracking_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_deleted": ride_tracking_deleted},
    }
    return res


async def get_drivers(
    request: Request,
    db: Session,
):

    query = db.query(models.Drivers)

    drivers_all = query.all()
    drivers_all = (
        [new_data.to_dict() for new_data in drivers_all] if drivers_all else drivers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_all": drivers_all},
    }
    return res


async def get_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    drivers_one = query.first()

    drivers_one = (
        (
            drivers_one.to_dict()
            if hasattr(drivers_one, "to_dict")
            else vars(drivers_one)
        )
        if drivers_one
        else drivers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_one": drivers_one},
    }
    return res


async def get_safety_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.SafetyContacts)

    safety_contacts_all = query.all()
    safety_contacts_all = (
        [new_data.to_dict() for new_data in safety_contacts_all]
        if safety_contacts_all
        else safety_contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_contacts_all": safety_contacts_all},
    }
    return res


async def get_safety_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SafetyContacts)
    query = query.filter(and_(models.SafetyContacts.id == id))

    safety_contacts_one = query.first()

    safety_contacts_one = (
        (
            safety_contacts_one.to_dict()
            if hasattr(safety_contacts_one, "to_dict")
            else vars(safety_contacts_one)
        )
        if safety_contacts_one
        else safety_contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_contacts_one": safety_contacts_one},
    }
    return res


async def post_safety_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostSafetyContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    contact_name: str = raw_data.contact_name
    contact_phone: str = raw_data.contact_phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "contact_name": contact_name,
        "contact_phone": contact_phone,
        "created_at_dt": created_at_dt,
    }
    new_safety_contacts = models.SafetyContacts(**record_to_be_added)
    db.add(new_safety_contacts)
    db.commit()
    db.refresh(new_safety_contacts)
    safety_contacts_inserted_record = new_safety_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_contacts_inserted_record": safety_contacts_inserted_record},
    }
    return res


async def put_safety_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSafetyContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    contact_name: str = raw_data.contact_name
    contact_phone: str = raw_data.contact_phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SafetyContacts)
    query = query.filter(and_(models.SafetyContacts.id == id))
    safety_contacts_edited_record = query.first()

    if safety_contacts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "contact_name": contact_name,
            "contact_phone": contact_phone,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(safety_contacts_edited_record, key, value)

        db.commit()

        db.refresh(safety_contacts_edited_record)

        safety_contacts_edited_record = (
            safety_contacts_edited_record.to_dict()
            if hasattr(safety_contacts_edited_record, "to_dict")
            else vars(safety_contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_contacts_edited_record": safety_contacts_edited_record},
    }
    return res


async def delete_safety_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SafetyContacts)
    query = query.filter(and_(models.SafetyContacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        safety_contacts_deleted = record_to_delete.to_dict()
    else:
        safety_contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"safety_contacts_deleted": safety_contacts_deleted},
    }
    return res


async def post_drivers(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrivers,
):
    user_id: Union[int, float] = raw_data.user_id
    vehicle_type: str = raw_data.vehicle_type
    vehicle_number: str = raw_data.vehicle_number
    license_number: str = raw_data.license_number
    is_verified: Union[int, float] = raw_data.is_verified
    is_online: Union[int, float] = raw_data.is_online
    rating_score: float = raw_data.rating_score
    current_location_lat: float = raw_data.current_location_lat
    current_location_lng: float = raw_data.current_location_lng
    total_earnings: float = raw_data.total_earnings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_online": is_online,
        "is_verified": is_verified,
        "rating_score": rating_score,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "license_number": license_number,
        "total_earnings": total_earnings,
        "vehicle_number": vehicle_number,
        "current_location_lat": current_location_lat,
        "current_location_lng": current_location_lng,
    }
    new_drivers = models.Drivers(**record_to_be_added)
    db.add(new_drivers)
    db.commit()
    db.refresh(new_drivers)
    drivers_inserted_record = new_drivers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_inserted_record": drivers_inserted_record},
    }
    return res


async def put_drivers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriversId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    vehicle_type: str = raw_data.vehicle_type
    vehicle_number: str = raw_data.vehicle_number
    license_number: str = raw_data.license_number
    is_verified: Union[int, float] = raw_data.is_verified
    is_online: Union[int, float] = raw_data.is_online
    rating_score: float = raw_data.rating_score
    current_location_lat: float = raw_data.current_location_lat
    current_location_lng: float = raw_data.current_location_lng
    total_earnings: float = raw_data.total_earnings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))
    drivers_edited_record = query.first()

    if drivers_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_online": is_online,
            "is_verified": is_verified,
            "rating_score": rating_score,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "license_number": license_number,
            "total_earnings": total_earnings,
            "vehicle_number": vehicle_number,
            "current_location_lat": current_location_lat,
            "current_location_lng": current_location_lng,
        }.items():
            setattr(drivers_edited_record, key, value)

        db.commit()

        db.refresh(drivers_edited_record)

        drivers_edited_record = (
            drivers_edited_record.to_dict()
            if hasattr(drivers_edited_record, "to_dict")
            else vars(drivers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_edited_record": drivers_edited_record},
    }
    return res


async def delete_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drivers_deleted = record_to_delete.to_dict()
    else:
        drivers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_deleted": drivers_deleted},
    }
    return res


async def get_support_tickets(
    request: Request,
    db: Session,
):

    query = db.query(models.SupportTickets)

    support_tickets_all = query.all()
    support_tickets_all = (
        [new_data.to_dict() for new_data in support_tickets_all]
        if support_tickets_all
        else support_tickets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_all": support_tickets_all},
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


async def get_support_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))

    support_tickets_one = query.first()

    support_tickets_one = (
        (
            support_tickets_one.to_dict()
            if hasattr(support_tickets_one, "to_dict")
            else vars(support_tickets_one)
        )
        if support_tickets_one
        else support_tickets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_one": support_tickets_one},
    }
    return res


async def post_support_tickets(
    request: Request,
    db: Session,
    raw_data: schemas.PostSupportTickets,
):
    raised_by: Union[int, float] = raw_data.raised_by
    ride_id: Union[int, float] = raw_data.ride_id
    subject: str = raw_data.subject
    description: str = raw_data.description
    status: str = raw_data.status
    resolved_by: Union[int, float] = raw_data.resolved_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "status": status,
        "ride_id": ride_id,
        "subject": subject,
        "raised_by": raised_by,
        "description": description,
        "resolved_by": resolved_by,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "resolved_at_dt": resolved_at_dt,
    }
    new_support_tickets = models.SupportTickets(**record_to_be_added)
    db.add(new_support_tickets)
    db.commit()
    db.refresh(new_support_tickets)
    support_tickets_inserted_record = new_support_tickets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_inserted_record": support_tickets_inserted_record},
    }
    return res


async def put_support_tickets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSupportTicketsId,
):
    id: str = raw_data.id
    raised_by: Union[int, float] = raw_data.raised_by
    ride_id: Union[int, float] = raw_data.ride_id
    subject: str = raw_data.subject
    description: str = raw_data.description
    status: str = raw_data.status
    resolved_by: Union[int, float] = raw_data.resolved_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))
    support_tickets_edited_record = query.first()

    if support_tickets_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "ride_id": ride_id,
            "subject": subject,
            "raised_by": raised_by,
            "description": description,
            "resolved_by": resolved_by,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "resolved_at_dt": resolved_at_dt,
        }.items():
            setattr(support_tickets_edited_record, key, value)

        db.commit()

        db.refresh(support_tickets_edited_record)

        support_tickets_edited_record = (
            support_tickets_edited_record.to_dict()
            if hasattr(support_tickets_edited_record, "to_dict")
            else vars(support_tickets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_edited_record": support_tickets_edited_record},
    }
    return res


async def get_promo_usages(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoUsages)

    promo_usages_all = query.all()
    promo_usages_all = (
        [new_data.to_dict() for new_data in promo_usages_all]
        if promo_usages_all
        else promo_usages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_usages_all": promo_usages_all},
    }
    return res


async def get_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    rides_one = query.first()

    rides_one = (
        (rides_one.to_dict() if hasattr(rides_one, "to_dict") else vars(rides_one))
        if rides_one
        else rides_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_one": rides_one},
    }
    return res


async def delete_support_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        support_tickets_deleted = record_to_delete.to_dict()
    else:
        support_tickets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_deleted": support_tickets_deleted},
    }
    return res


async def get_promo_usages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoUsages)
    query = query.filter(and_(models.PromoUsages.id == id))

    promo_usages_one = query.first()

    promo_usages_one = (
        (
            promo_usages_one.to_dict()
            if hasattr(promo_usages_one, "to_dict")
            else vars(promo_usages_one)
        )
        if promo_usages_one
        else promo_usages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_usages_one": promo_usages_one},
    }
    return res


async def post_promo_usages(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoUsages,
):
    promo_id: Union[int, float] = raw_data.promo_id
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    discount_applied: float = raw_data.discount_applied
    used_at_dt: str = convert_to_datetime(raw_data.used_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "user_id": user_id,
        "promo_id": promo_id,
        "used_at_dt": used_at_dt,
        "discount_applied": discount_applied,
    }
    new_promo_usages = models.PromoUsages(**record_to_be_added)
    db.add(new_promo_usages)
    db.commit()
    db.refresh(new_promo_usages)
    promo_usages_inserted_record = new_promo_usages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_usages_inserted_record": promo_usages_inserted_record},
    }
    return res


async def put_promo_usages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoUsagesId,
):
    id: str = raw_data.id
    promo_id: Union[int, float] = raw_data.promo_id
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    discount_applied: float = raw_data.discount_applied
    used_at_dt: str = convert_to_datetime(raw_data.used_at_dt)

    query = db.query(models.PromoUsages)
    query = query.filter(and_(models.PromoUsages.id == id))
    promo_usages_edited_record = query.first()

    if promo_usages_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "user_id": user_id,
            "promo_id": promo_id,
            "used_at_dt": used_at_dt,
            "discount_applied": discount_applied,
        }.items():
            setattr(promo_usages_edited_record, key, value)

        db.commit()

        db.refresh(promo_usages_edited_record)

        promo_usages_edited_record = (
            promo_usages_edited_record.to_dict()
            if hasattr(promo_usages_edited_record, "to_dict")
            else vars(promo_usages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_usages_edited_record": promo_usages_edited_record},
    }
    return res


async def delete_promo_usages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoUsages)
    query = query.filter(and_(models.PromoUsages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_usages_deleted = record_to_delete.to_dict()
    else:
        promo_usages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_usages_deleted": promo_usages_deleted},
    }
    return res


async def put_promotions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromotionsId,
):
    id: str = raw_data.id
    promo_code: str = raw_data.promo_code
    description: str = raw_data.description
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_discount: float = raw_data.max_discount
    min_fare: float = raw_data.min_fare
    festival_name: str = raw_data.festival_name
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    usage_limit: Union[int, float] = raw_data.usage_limit
    times_used: Union[int, float] = raw_data.times_used
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))
    promotions_edited_record = query.first()

    if promotions_edited_record:
        for key, value in {
            "id": id,
            "min_fare": min_fare,
            "is_active": is_active,
            "promo_code": promo_code,
            "times_used": times_used,
            "description": description,
            "usage_limit": usage_limit,
            "max_discount": max_discount,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "festival_name": festival_name,
            "valid_from_dt": valid_from_dt,
            "discount_value": discount_value,
            "valid_until_dt": valid_until_dt,
        }.items():
            setattr(promotions_edited_record, key, value)

        db.commit()

        db.refresh(promotions_edited_record)

        promotions_edited_record = (
            promotions_edited_record.to_dict()
            if hasattr(promotions_edited_record, "to_dict")
            else vars(promotions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_edited_record": promotions_edited_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    ride_id: Union[int, float] = raw_data.ride_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewee_id: Union[int, float] = raw_data.reviewee_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "ride_id": ride_id,
        "reviewee_id": reviewee_id,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def delete_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Promotions)
    query = query.filter(and_(models.Promotions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promotions_deleted = record_to_delete.to_dict()
    else:
        promotions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promotions_deleted": promotions_deleted},
    }
    return res


async def delete_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rides_deleted = record_to_delete.to_dict()
    else:
        rides_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_deleted": rides_deleted},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewee_id: Union[int, float] = raw_data.reviewee_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "ride_id": ride_id,
            "reviewee_id": reviewee_id,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    preferred_language: str = raw_data.preferred_language
    wallet_balance: float = raw_data.wallet_balance
    home_address: str = raw_data.home_address
    work_address: str = raw_data.work_address
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "home_address": home_address,
        "phone_number": phone_number,
        "work_address": work_address,
        "updated_at_dt": updated_at_dt,
        "wallet_balance": wallet_balance,
        "preferred_language": preferred_language,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    preferred_language: str = raw_data.preferred_language
    wallet_balance: float = raw_data.wallet_balance
    home_address: str = raw_data.home_address
    work_address: str = raw_data.work_address
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "home_address": home_address,
            "phone_number": phone_number,
            "work_address": work_address,
            "updated_at_dt": updated_at_dt,
            "wallet_balance": wallet_balance,
            "preferred_language": preferred_language,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_driver_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverDocuments)

    driver_documents_all = query.all()
    driver_documents_all = (
        [new_data.to_dict() for new_data in driver_documents_all]
        if driver_documents_all
        else driver_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_all": driver_documents_all},
    }
    return res


async def get_driver_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))

    driver_documents_one = query.first()

    driver_documents_one = (
        (
            driver_documents_one.to_dict()
            if hasattr(driver_documents_one, "to_dict")
            else vars(driver_documents_one)
        )
        if driver_documents_one
        else driver_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_one": driver_documents_one},
    }
    return res


async def post_driver_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverDocuments,
):
    driver_id: Union[int, float] = raw_data.driver_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    is_approved: Union[int, float] = raw_data.is_approved
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "driver_id": driver_id,
        "is_approved": is_approved,
        "document_url": document_url,
        "document_type": document_type,
        "reviewed_at_dt": reviewed_at_dt,
        "uploaded_at_dt": uploaded_at_dt,
    }
    new_driver_documents = models.DriverDocuments(**record_to_be_added)
    db.add(new_driver_documents)
    db.commit()
    db.refresh(new_driver_documents)
    driver_documents_inserted_record = new_driver_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_inserted_record": driver_documents_inserted_record},
    }
    return res


async def put_driver_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverDocumentsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    is_approved: Union[int, float] = raw_data.is_approved
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))
    driver_documents_edited_record = query.first()

    if driver_documents_edited_record:
        for key, value in {
            "id": id,
            "driver_id": driver_id,
            "is_approved": is_approved,
            "document_url": document_url,
            "document_type": document_type,
            "reviewed_at_dt": reviewed_at_dt,
            "uploaded_at_dt": uploaded_at_dt,
        }.items():
            setattr(driver_documents_edited_record, key, value)

        db.commit()

        db.refresh(driver_documents_edited_record)

        driver_documents_edited_record = (
            driver_documents_edited_record.to_dict()
            if hasattr(driver_documents_edited_record, "to_dict")
            else vars(driver_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_edited_record": driver_documents_edited_record},
    }
    return res


async def delete_driver_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_documents_deleted = record_to_delete.to_dict()
    else:
        driver_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_deleted": driver_documents_deleted},
    }
    return res


async def get_sos_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.SosAlerts)

    sos_alerts_all = query.all()
    sos_alerts_all = (
        [new_data.to_dict() for new_data in sos_alerts_all]
        if sos_alerts_all
        else sos_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_alerts_all": sos_alerts_all},
    }
    return res


async def get_sos_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosAlerts)
    query = query.filter(and_(models.SosAlerts.id == id))

    sos_alerts_one = query.first()

    sos_alerts_one = (
        (
            sos_alerts_one.to_dict()
            if hasattr(sos_alerts_one, "to_dict")
            else vars(sos_alerts_one)
        )
        if sos_alerts_one
        else sos_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_alerts_one": sos_alerts_one},
    }
    return res


async def post_sos_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosAlerts,
):
    ride_id: Union[int, float] = raw_data.ride_id
    triggered_by: Union[int, float] = raw_data.triggered_by
    trigger_lat: float = raw_data.trigger_lat
    trigger_lng: float = raw_data.trigger_lng
    alert_status: str = raw_data.alert_status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "trigger_lat": trigger_lat,
        "trigger_lng": trigger_lng,
        "alert_status": alert_status,
        "triggered_by": triggered_by,
        "resolved_at_dt": resolved_at_dt,
        "triggered_at_dt": triggered_at_dt,
    }
    new_sos_alerts = models.SosAlerts(**record_to_be_added)
    db.add(new_sos_alerts)
    db.commit()
    db.refresh(new_sos_alerts)
    sos_alerts_inserted_record = new_sos_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_alerts_inserted_record": sos_alerts_inserted_record},
    }
    return res


async def put_sos_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosAlertsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    triggered_by: Union[int, float] = raw_data.triggered_by
    trigger_lat: float = raw_data.trigger_lat
    trigger_lng: float = raw_data.trigger_lng
    alert_status: str = raw_data.alert_status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.SosAlerts)
    query = query.filter(and_(models.SosAlerts.id == id))
    sos_alerts_edited_record = query.first()

    if sos_alerts_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "trigger_lat": trigger_lat,
            "trigger_lng": trigger_lng,
            "alert_status": alert_status,
            "triggered_by": triggered_by,
            "resolved_at_dt": resolved_at_dt,
            "triggered_at_dt": triggered_at_dt,
        }.items():
            setattr(sos_alerts_edited_record, key, value)

        db.commit()

        db.refresh(sos_alerts_edited_record)

        sos_alerts_edited_record = (
            sos_alerts_edited_record.to_dict()
            if hasattr(sos_alerts_edited_record, "to_dict")
            else vars(sos_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_alerts_edited_record": sos_alerts_edited_record},
    }
    return res


async def delete_sos_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosAlerts)
    query = query.filter(and_(models.SosAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_alerts_deleted = record_to_delete.to_dict()
    else:
        sos_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_alerts_deleted": sos_alerts_deleted},
    }
    return res


async def get_festival_surges(
    request: Request,
    db: Session,
):

    query = db.query(models.FestivalSurges)

    festival_surges_all = query.all()
    festival_surges_all = (
        [new_data.to_dict() for new_data in festival_surges_all]
        if festival_surges_all
        else festival_surges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"festival_surges_all": festival_surges_all},
    }
    return res


async def get_festival_surges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FestivalSurges)
    query = query.filter(and_(models.FestivalSurges.id == id))

    festival_surges_one = query.first()

    festival_surges_one = (
        (
            festival_surges_one.to_dict()
            if hasattr(festival_surges_one, "to_dict")
            else vars(festival_surges_one)
        )
        if festival_surges_one
        else festival_surges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"festival_surges_one": festival_surges_one},
    }
    return res


async def post_festival_surges(
    request: Request,
    db: Session,
    raw_data: schemas.PostFestivalSurges,
):
    festival_name: str = raw_data.festival_name
    surge_multiplier: float = raw_data.surge_multiplier
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    affected_cities: str = raw_data.affected_cities
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "end_dt": end_dt,
        "start_dt": start_dt,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "festival_name": festival_name,
        "affected_cities": affected_cities,
        "surge_multiplier": surge_multiplier,
    }
    new_festival_surges = models.FestivalSurges(**record_to_be_added)
    db.add(new_festival_surges)
    db.commit()
    db.refresh(new_festival_surges)
    festival_surges_inserted_record = new_festival_surges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"festival_surges_inserted_record": festival_surges_inserted_record},
    }
    return res


async def put_festival_surges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFestivalSurgesId,
):
    id: str = raw_data.id
    festival_name: str = raw_data.festival_name
    surge_multiplier: float = raw_data.surge_multiplier
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    affected_cities: str = raw_data.affected_cities
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FestivalSurges)
    query = query.filter(and_(models.FestivalSurges.id == id))
    festival_surges_edited_record = query.first()

    if festival_surges_edited_record:
        for key, value in {
            "id": id,
            "end_dt": end_dt,
            "start_dt": start_dt,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "festival_name": festival_name,
            "affected_cities": affected_cities,
            "surge_multiplier": surge_multiplier,
        }.items():
            setattr(festival_surges_edited_record, key, value)

        db.commit()

        db.refresh(festival_surges_edited_record)

        festival_surges_edited_record = (
            festival_surges_edited_record.to_dict()
            if hasattr(festival_surges_edited_record, "to_dict")
            else vars(festival_surges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"festival_surges_edited_record": festival_surges_edited_record},
    }
    return res


async def delete_festival_surges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FestivalSurges)
    query = query.filter(and_(models.FestivalSurges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        festival_surges_deleted = record_to_delete.to_dict()
    else:
        festival_surges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"festival_surges_deleted": festival_surges_deleted},
    }
    return res


async def get_city_zones(
    request: Request,
    db: Session,
):

    query = db.query(models.CityZones)

    city_zones_all = query.all()
    city_zones_all = (
        [new_data.to_dict() for new_data in city_zones_all]
        if city_zones_all
        else city_zones_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"city_zones_all": city_zones_all},
    }
    return res


async def get_city_zones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CityZones)
    query = query.filter(and_(models.CityZones.id == id))

    city_zones_one = query.first()

    city_zones_one = (
        (
            city_zones_one.to_dict()
            if hasattr(city_zones_one, "to_dict")
            else vars(city_zones_one)
        )
        if city_zones_one
        else city_zones_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"city_zones_one": city_zones_one},
    }
    return res


async def post_city_zones(
    request: Request,
    db: Session,
    raw_data: schemas.PostCityZones,
):
    city_name: str = raw_data.city_name
    zone_name: str = raw_data.zone_name
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "base_fare": base_fare,
        "city_name": city_name,
        "is_active": is_active,
        "zone_name": zone_name,
        "per_km_rate": per_km_rate,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_city_zones = models.CityZones(**record_to_be_added)
    db.add(new_city_zones)
    db.commit()
    db.refresh(new_city_zones)
    city_zones_inserted_record = new_city_zones.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"city_zones_inserted_record": city_zones_inserted_record},
    }
    return res


async def put_city_zones_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCityZonesId,
):
    id: str = raw_data.id
    city_name: str = raw_data.city_name
    zone_name: str = raw_data.zone_name
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CityZones)
    query = query.filter(and_(models.CityZones.id == id))
    city_zones_edited_record = query.first()

    if city_zones_edited_record:
        for key, value in {
            "id": id,
            "base_fare": base_fare,
            "city_name": city_name,
            "is_active": is_active,
            "zone_name": zone_name,
            "per_km_rate": per_km_rate,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(city_zones_edited_record, key, value)

        db.commit()

        db.refresh(city_zones_edited_record)

        city_zones_edited_record = (
            city_zones_edited_record.to_dict()
            if hasattr(city_zones_edited_record, "to_dict")
            else vars(city_zones_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"city_zones_edited_record": city_zones_edited_record},
    }
    return res


async def delete_city_zones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CityZones)
    query = query.filter(and_(models.CityZones.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        city_zones_deleted = record_to_delete.to_dict()
    else:
        city_zones_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"city_zones_deleted": city_zones_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    ride_id: Union[int, float] = raw_data.ride_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "ride_id": ride_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    ride_id: Union[int, float] = raw_data.ride_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "ride_id": ride_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def get_ride_tracking_indexes(
    request: Request,
    db: Session,
):

    query = db.query(models.RideTrackingIndexes)

    ride_tracking_indexes_all = query.all()
    ride_tracking_indexes_all = (
        [new_data.to_dict() for new_data in ride_tracking_indexes_all]
        if ride_tracking_indexes_all
        else ride_tracking_indexes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_indexes_all": ride_tracking_indexes_all},
    }
    return res


async def get_ride_tracking_indexes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideTrackingIndexes)
    query = query.filter(and_(models.RideTrackingIndexes.id == id))

    ride_tracking_indexes_one = query.first()

    ride_tracking_indexes_one = (
        (
            ride_tracking_indexes_one.to_dict()
            if hasattr(ride_tracking_indexes_one, "to_dict")
            else vars(ride_tracking_indexes_one)
        )
        if ride_tracking_indexes_one
        else ride_tracking_indexes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_indexes_one": ride_tracking_indexes_one},
    }
    return res


async def post_ride_tracking_indexes(
    request: Request,
    db: Session,
    raw_data: schemas.PostRideTrackingIndexes,
):
    ride_id: Union[int, float] = raw_data.ride_id

    record_to_be_added = {"ride_id": ride_id}
    new_ride_tracking_indexes = models.RideTrackingIndexes(**record_to_be_added)
    db.add(new_ride_tracking_indexes)
    db.commit()
    db.refresh(new_ride_tracking_indexes)
    ride_tracking_indexes_inserted_record = new_ride_tracking_indexes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ride_tracking_indexes_inserted_record": ride_tracking_indexes_inserted_record
        },
    }
    return res


async def put_ride_tracking_indexes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRideTrackingIndexesId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id

    query = db.query(models.RideTrackingIndexes)
    query = query.filter(and_(models.RideTrackingIndexes.id == id))
    ride_tracking_indexes_edited_record = query.first()

    if ride_tracking_indexes_edited_record:
        for key, value in {"id": id, "ride_id": ride_id}.items():
            setattr(ride_tracking_indexes_edited_record, key, value)

        db.commit()

        db.refresh(ride_tracking_indexes_edited_record)

        ride_tracking_indexes_edited_record = (
            ride_tracking_indexes_edited_record.to_dict()
            if hasattr(ride_tracking_indexes_edited_record, "to_dict")
            else vars(ride_tracking_indexes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ride_tracking_indexes_edited_record": ride_tracking_indexes_edited_record
        },
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    ride_id: Union[int, float] = raw_data.ride_id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    payment_mode: str = raw_data.payment_mode
    transaction_ref: str = raw_data.transaction_ref
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "status": status,
        "ride_id": ride_id,
        "user_id": user_id,
        "paid_at_dt": paid_at_dt,
        "payment_mode": payment_mode,
        "created_at_dt": created_at_dt,
        "transaction_ref": transaction_ref,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    payment_mode: str = raw_data.payment_mode
    transaction_ref: str = raw_data.transaction_ref
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "status": status,
            "ride_id": ride_id,
            "user_id": user_id,
            "paid_at_dt": paid_at_dt,
            "payment_mode": payment_mode,
            "created_at_dt": created_at_dt,
            "transaction_ref": transaction_ref,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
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
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "password": password,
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
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "password": password,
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


async def delete_ride_tracking_indexes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideTrackingIndexes)
    query = query.filter(and_(models.RideTrackingIndexes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ride_tracking_indexes_deleted = record_to_delete.to_dict()
    else:
        ride_tracking_indexes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_tracking_indexes_deleted": ride_tracking_indexes_deleted},
    }
    return res
