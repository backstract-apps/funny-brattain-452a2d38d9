from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CityZones(BaseModel):
    city_name: str
    zone_name: str
    base_fare: float
    per_km_rate: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCityZones(BaseModel):
    city_name: str
    zone_name: str
    base_fare: float
    per_km_rate: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DriverDocuments(BaseModel):
    driver_id: int
    document_type: str
    document_url: str
    is_approved: int
    uploaded_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None


class ReadDriverDocuments(BaseModel):
    driver_id: int
    document_type: str
    document_url: str
    is_approved: int
    uploaded_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DriverEarnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_amount: float
    commission_amount: float
    net_amount: float
    earning_date: str
    created_at_dt: Optional[Any]=None


class ReadDriverEarnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_amount: float
    commission_amount: float
    net_amount: float
    earning_date: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Drivers(BaseModel):
    user_id: int
    vehicle_type: str
    vehicle_number: str
    license_number: str
    is_verified: int
    is_online: int
    rating_score: float
    current_location_lat: Optional[float]=None
    current_location_lng: Optional[float]=None
    total_earnings: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDrivers(BaseModel):
    user_id: int
    vehicle_type: str
    vehicle_number: str
    license_number: str
    is_verified: int
    is_online: int
    rating_score: float
    current_location_lat: Optional[float]=None
    current_location_lng: Optional[float]=None
    total_earnings: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FareRules(BaseModel):
    ride_type: str
    origin_city: str
    destination_city: Optional[str]=None
    base_fare: float
    per_km_rate: float
    surge_multiplier: float
    is_intercity: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFareRules(BaseModel):
    ride_type: str
    origin_city: str
    destination_city: Optional[str]=None
    base_fare: float
    per_km_rate: float
    surge_multiplier: float
    is_intercity: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FestivalSurges(BaseModel):
    festival_name: str
    surge_multiplier: float
    start_dt: Any
    end_dt: Any
    affected_cities: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadFestivalSurges(BaseModel):
    festival_name: str
    surge_multiplier: float
    start_dt: Any
    end_dt: Any
    affected_cities: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    body: str
    notification_type: str
    is_read: int
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    body: str
    notification_type: str
    is_read: int
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    ride_id: int
    user_id: int
    amount: float
    payment_mode: str
    transaction_ref: Optional[str]=None
    status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    ride_id: int
    user_id: int
    amount: float
    payment_mode: str
    transaction_ref: Optional[str]=None
    status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    preferred_language: str
    wallet_balance: float
    home_address: Optional[str]=None
    work_address: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    preferred_language: str
    wallet_balance: float
    home_address: Optional[str]=None
    work_address: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoUsages(BaseModel):
    promo_id: int
    user_id: int
    ride_id: int
    discount_applied: float
    used_at_dt: Optional[Any]=None


class ReadPromoUsages(BaseModel):
    promo_id: int
    user_id: int
    ride_id: int
    discount_applied: float
    used_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Promotions(BaseModel):
    promo_code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    max_discount: Optional[float]=None
    min_fare: Optional[float]=None
    festival_name: Optional[str]=None
    valid_from_dt: Any
    valid_until_dt: Any
    usage_limit: Optional[Union[int, float]]=None
    times_used: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadPromotions(BaseModel):
    promo_code: str
    description: Optional[str]=None
    discount_type: str
    discount_value: float
    max_discount: Optional[float]=None
    min_fare: Optional[float]=None
    festival_name: Optional[str]=None
    valid_from_dt: Any
    valid_until_dt: Any
    usage_limit: Optional[Union[int, float]]=None
    times_used: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    ride_id: int
    reviewer_id: int
    reviewee_id: int
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    ride_id: int
    reviewer_id: int
    reviewee_id: int
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RideTracking(BaseModel):
    ride_id: int
    driver_lat: float
    driver_lng: float
    recorded_at_dt: Any


class ReadRideTracking(BaseModel):
    ride_id: int
    driver_lat: float
    driver_lng: float
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class RideTrackingIndexes(BaseModel):
    ride_id: int


class ReadRideTrackingIndexes(BaseModel):
    ride_id: int
    class Config:
        from_attributes = True


class Rides(BaseModel):
    passenger_id: int
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    drop_address: str
    drop_lat: float
    drop_lng: float
    ride_type: str
    fare_amount: float
    surge_multiplier: float
    payment_mode: str
    payment_status: str
    status: str
    is_intercity: int
    scheduled_at_dt: Optional[Any]=None
    accepted_at_dt: Optional[Any]=None
    pickup_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    cancellation_reason: Optional[str]=None
    distance_km: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRides(BaseModel):
    passenger_id: int
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    drop_address: str
    drop_lat: float
    drop_lng: float
    ride_type: str
    fare_amount: float
    surge_multiplier: float
    payment_mode: str
    payment_status: str
    status: str
    is_intercity: int
    scheduled_at_dt: Optional[Any]=None
    accepted_at_dt: Optional[Any]=None
    pickup_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    cancellation_reason: Optional[str]=None
    distance_km: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SafetyContacts(BaseModel):
    user_id: int
    contact_name: str
    contact_phone: str
    created_at_dt: Optional[Any]=None


class ReadSafetyContacts(BaseModel):
    user_id: int
    contact_name: str
    contact_phone: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SosAlerts(BaseModel):
    ride_id: int
    triggered_by: int
    trigger_lat: Optional[float]=None
    trigger_lng: Optional[float]=None
    alert_status: str
    triggered_at_dt: Any
    resolved_at_dt: Optional[Any]=None


class ReadSosAlerts(BaseModel):
    ride_id: int
    triggered_by: int
    trigger_lat: Optional[float]=None
    trigger_lng: Optional[float]=None
    alert_status: str
    triggered_at_dt: Any
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SupportTickets(BaseModel):
    raised_by: int
    ride_id: Optional[Union[int, float]]=None
    subject: str
    description: str
    status: str
    resolved_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None


class ReadSupportTickets(BaseModel):
    raised_by: int
    ride_id: Optional[Union[int, float]]=None
    subject: str
    description: str
    status: str
    resolved_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    role: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    role: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WalletTransactions(BaseModel):
    user_id: int
    amount: float
    transaction_type: str
    description: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadWalletTransactions(BaseModel):
    user_id: int
    amount: float
    transaction_type: str
    description: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostRides(BaseModel):
    passenger_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str = Field(..., max_length=100)
    pickup_lat: Any = Field(...)
    pickup_lng: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_lat: Any = Field(...)
    drop_lng: Any = Field(...)
    ride_type: str = Field(..., max_length=20)
    fare_amount: Any = Field(...)
    surge_multiplier: Any = Field(...)
    payment_mode: str = Field(..., max_length=20)
    payment_status: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    is_intercity: Union[int, float] = Field(...)
    scheduled_at_dt: Optional[str]=None
    accepted_at_dt: Optional[str]=None
    pickup_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    cancellation_reason: Optional[str]=None
    distance_km: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRidesId(BaseModel):
    id: str = Field(..., max_length=100)
    passenger_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str = Field(..., max_length=100)
    pickup_lat: Any = Field(...)
    pickup_lng: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_lat: Any = Field(...)
    drop_lng: Any = Field(...)
    ride_type: str = Field(..., max_length=20)
    fare_amount: Any = Field(...)
    surge_multiplier: Any = Field(...)
    payment_mode: str = Field(..., max_length=20)
    payment_status: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    is_intercity: Union[int, float] = Field(...)
    scheduled_at_dt: Optional[str]=None
    accepted_at_dt: Optional[str]=None
    pickup_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    cancellation_reason: Optional[str]=None
    distance_km: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromotions(BaseModel):
    promo_code: str = Field(..., max_length=50)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_discount: Optional[Any]=None
    min_fare: Optional[Any]=None
    festival_name: Optional[str]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    usage_limit: Optional[Union[int, float]]=None
    times_used: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWalletTransactions(BaseModel):
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=20)
    description: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalletTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=20)
    description: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDriverEarnings(BaseModel):
    driver_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    gross_amount: Any = Field(...)
    commission_amount: Any = Field(...)
    net_amount: Any = Field(...)
    earning_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverEarningsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    gross_amount: Any = Field(...)
    commission_amount: Any = Field(...)
    net_amount: Any = Field(...)
    earning_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFareRules(BaseModel):
    ride_type: str = Field(..., max_length=20)
    origin_city: str = Field(..., max_length=100)
    destination_city: Optional[str]=None
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    surge_multiplier: Any = Field(...)
    is_intercity: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFareRulesId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_type: str = Field(..., max_length=20)
    origin_city: str = Field(..., max_length=100)
    destination_city: Optional[str]=None
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    surge_multiplier: Any = Field(...)
    is_intercity: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRideTracking(BaseModel):
    ride_id: Union[int, float] = Field(...)
    driver_lat: Any = Field(...)
    driver_lng: Any = Field(...)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutRideTrackingId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    driver_lat: Any = Field(...)
    driver_lng: Any = Field(...)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSafetyContacts(BaseModel):
    user_id: Union[int, float] = Field(...)
    contact_name: str = Field(..., max_length=100)
    contact_phone: str = Field(..., max_length=15)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSafetyContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    contact_name: str = Field(..., max_length=100)
    contact_phone: str = Field(..., max_length=15)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrivers(BaseModel):
    user_id: Union[int, float] = Field(...)
    vehicle_type: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    license_number: str = Field(..., max_length=50)
    is_verified: Union[int, float] = Field(...)
    is_online: Union[int, float] = Field(...)
    rating_score: Any = Field(...)
    current_location_lat: Optional[Any]=None
    current_location_lng: Optional[Any]=None
    total_earnings: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriversId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    vehicle_type: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    license_number: str = Field(..., max_length=50)
    is_verified: Union[int, float] = Field(...)
    is_online: Union[int, float] = Field(...)
    rating_score: Any = Field(...)
    current_location_lat: Optional[Any]=None
    current_location_lng: Optional[Any]=None
    total_earnings: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSupportTickets(BaseModel):
    raised_by: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    subject: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    resolved_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSupportTicketsId(BaseModel):
    id: str = Field(..., max_length=100)
    raised_by: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    subject: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    resolved_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoUsages(BaseModel):
    promo_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)
    used_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoUsagesId(BaseModel):
    id: str = Field(..., max_length=100)
    promo_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)
    used_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromotionsId(BaseModel):
    id: str = Field(..., max_length=100)
    promo_code: str = Field(..., max_length=50)
    description: Optional[str]=None
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_discount: Optional[Any]=None
    min_fare: Optional[Any]=None
    festival_name: Optional[str]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    usage_limit: Optional[Union[int, float]]=None
    times_used: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    ride_id: Union[int, float] = Field(...)
    reviewer_id: Union[int, float] = Field(...)
    reviewee_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    reviewer_id: Union[int, float] = Field(...)
    reviewee_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    preferred_language: str = Field(..., max_length=10)
    wallet_balance: Any = Field(...)
    home_address: Optional[str]=None
    work_address: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    preferred_language: str = Field(..., max_length=10)
    wallet_balance: Any = Field(...)
    home_address: Optional[str]=None
    work_address: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDriverDocuments(BaseModel):
    driver_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=100)
    is_approved: Union[int, float] = Field(...)
    uploaded_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=100)
    is_approved: Union[int, float] = Field(...)
    uploaded_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSosAlerts(BaseModel):
    ride_id: Union[int, float] = Field(...)
    triggered_by: Union[int, float] = Field(...)
    trigger_lat: Optional[Any]=None
    trigger_lng: Optional[Any]=None
    alert_status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    triggered_by: Union[int, float] = Field(...)
    trigger_lat: Optional[Any]=None
    trigger_lng: Optional[Any]=None
    alert_status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFestivalSurges(BaseModel):
    festival_name: str = Field(..., max_length=100)
    surge_multiplier: Any = Field(...)
    start_dt: str = Field(..., max_length=100)
    end_dt: str = Field(..., max_length=100)
    affected_cities: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFestivalSurgesId(BaseModel):
    id: str = Field(..., max_length=100)
    festival_name: str = Field(..., max_length=100)
    surge_multiplier: Any = Field(...)
    start_dt: str = Field(..., max_length=100)
    end_dt: str = Field(..., max_length=100)
    affected_cities: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCityZones(BaseModel):
    city_name: str = Field(..., max_length=100)
    zone_name: str = Field(..., max_length=100)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCityZonesId(BaseModel):
    id: str = Field(..., max_length=100)
    city_name: str = Field(..., max_length=100)
    zone_name: str = Field(..., max_length=100)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    is_read: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    is_read: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRideTrackingIndexes(BaseModel):
    ride_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutRideTrackingIndexesId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    ride_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    payment_mode: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    payment_mode: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetRideTrackingIdQueryParams(BaseModel):
    """Query parameter validation for get_ride_tracking_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromotionsIdQueryParams(BaseModel):
    """Query parameter validation for get_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriverEarningsIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverEarningsIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFareRulesIdQueryParams(BaseModel):
    """Query parameter validation for get_fare_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFareRulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_fare_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRideTrackingIdQueryParams(BaseModel):
    """Query parameter validation for delete_ride_tracking_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriversIdQueryParams(BaseModel):
    """Query parameter validation for get_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSafetyContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_safety_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSafetyContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_safety_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriversIdQueryParams(BaseModel):
    """Query parameter validation for delete_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSupportTicketsIdQueryParams(BaseModel):
    """Query parameter validation for get_support_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRidesIdQueryParams(BaseModel):
    """Query parameter validation for get_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSupportTicketsIdQueryParams(BaseModel):
    """Query parameter validation for delete_support_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoUsagesIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_usages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoUsagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_usages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromotionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRidesIdQueryParams(BaseModel):
    """Query parameter validation for delete_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriverDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSosAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFestivalSurgesIdQueryParams(BaseModel):
    """Query parameter validation for get_festival_surges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFestivalSurgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_festival_surges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCityZonesIdQueryParams(BaseModel):
    """Query parameter validation for get_city_zones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCityZonesIdQueryParams(BaseModel):
    """Query parameter validation for delete_city_zones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRideTrackingIndexesIdQueryParams(BaseModel):
    """Query parameter validation for get_ride_tracking_indexes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRideTrackingIndexesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ride_tracking_indexes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
