from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CityZones(Base):
    __tablename__ = "city_zones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    city_name = Column(String)
    zone_name = Column(String)
    base_fare = Column(Float)
    per_km_rate = Column(Float)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DriverDocuments(Base):
    __tablename__ = "driver_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    document_type = Column(String)
    document_url = Column(String)
    is_approved = Column(Integer)
    uploaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DriverEarnings(Base):
    __tablename__ = "driver_earnings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    ride_id = Column(Integer)
    gross_amount = Column(Float)
    commission_amount = Column(Float)
    net_amount = Column(Float)
    earning_date = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Drivers(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    vehicle_type = Column(String)
    vehicle_number = Column(String)
    license_number = Column(String)
    is_verified = Column(Integer)
    is_online = Column(Integer)
    rating_score = Column(Float)
    current_location_lat = Column(Float, nullable=True)
    current_location_lng = Column(Float, nullable=True)
    total_earnings = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FareRules(Base):
    __tablename__ = "fare_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_type = Column(String)
    origin_city = Column(String)
    destination_city = Column(String, nullable=True)
    base_fare = Column(Float)
    per_km_rate = Column(Float)
    surge_multiplier = Column(Float)
    is_intercity = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FestivalSurges(Base):
    __tablename__ = "festival_surges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    festival_name = Column(String)
    surge_multiplier = Column(Float)
    start_dt = Column(DateTime, server_default=text_sql("now()"))
    end_dt = Column(DateTime, server_default=text_sql("now()"))
    affected_cities = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String)
    notification_type = Column(String)
    is_read = Column(Integer)
    ride_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    user_id = Column(Integer)
    amount = Column(Float)
    payment_mode = Column(String)
    transaction_ref = Column(String, nullable=True)
    status = Column(String)
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    phone_number = Column(String)
    preferred_language = Column(String)
    wallet_balance = Column(Float)
    home_address = Column(String, nullable=True)
    work_address = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PromoUsages(Base):
    __tablename__ = "promo_usages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    promo_id = Column(Integer)
    user_id = Column(Integer)
    ride_id = Column(Integer)
    discount_applied = Column(Float)
    used_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Promotions(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    promo_code = Column(String)
    description = Column(String, nullable=True)
    discount_type = Column(String)
    discount_value = Column(Float)
    max_discount = Column(Float, nullable=True)
    min_fare = Column(Float, nullable=True)
    festival_name = Column(String, nullable=True)
    valid_from_dt = Column(DateTime, server_default=text_sql("now()"))
    valid_until_dt = Column(DateTime, server_default=text_sql("now()"))
    usage_limit = Column(Integer, nullable=True)
    times_used = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    reviewer_id = Column(Integer)
    reviewee_id = Column(Integer)
    rating = Column(Integer)
    comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RideTracking(Base):
    __tablename__ = "ride_tracking"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    driver_lat = Column(Float)
    driver_lng = Column(Float)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class RideTrackingIndexes(Base):
    __tablename__ = "ride_tracking_indexes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)


class Rides(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    passenger_id = Column(Integer)
    driver_id = Column(Integer, nullable=True)
    pickup_address = Column(String)
    pickup_lat = Column(Float)
    pickup_lng = Column(Float)
    drop_address = Column(String)
    drop_lat = Column(Float)
    drop_lng = Column(Float)
    ride_type = Column(String)
    fare_amount = Column(Float)
    surge_multiplier = Column(Float)
    payment_mode = Column(String)
    payment_status = Column(String)
    status = Column(String)
    is_intercity = Column(Integer)
    scheduled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    accepted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    pickup_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancelled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancellation_reason = Column(String, nullable=True)
    distance_km = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SafetyContacts(Base):
    __tablename__ = "safety_contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    contact_name = Column(String)
    contact_phone = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SosAlerts(Base):
    __tablename__ = "sos_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    triggered_by = Column(Integer)
    trigger_lat = Column(Float, nullable=True)
    trigger_lng = Column(Float, nullable=True)
    alert_status = Column(String)
    triggered_at_dt = Column(DateTime, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SupportTickets(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    raised_by = Column(Integer)
    ride_id = Column(Integer, nullable=True)
    subject = Column(String)
    description = Column(String)
    status = Column(String)
    resolved_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    role = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WalletTransactions(Base):
    __tablename__ = "wallet_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    amount = Column(Float)
    transaction_type = Column(String)
    description = Column(String, nullable=True)
    reference_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


