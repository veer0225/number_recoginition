"""
User service for authentication and user management
"""

from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from loguru import logger

from app.core.config import settings
from app.core.security import verify_password, get_password_hash
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


class UserService:
    """Service for managing user operations"""
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        try:
            return db.query(User).filter(User.id == user_id).first()
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            return None
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            return db.query(User).filter(User.email == email).first()
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {e}")
            return None
    
    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            return db.query(User).filter(User.username == username).first()
        except Exception as e:
            logger.error(f"Error getting user by username {username}: {e}")
            return None
    
    def create_user(self, db: Session, user_data: UserCreate) -> User:
        """Create a new user"""
        try:
            # Hash password
            hashed_password = get_password_hash(user_data.password)
            
            # Create user object
            user = User(
                username=user_data.username,
                email=user_data.email,
                full_name=user_data.full_name,
                hashed_password=hashed_password
            )
            
            db.add(user)
            db.commit()
            db.refresh(user)
            
            logger.info(f"Created new user: {user.username}")
            return user
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            db.rollback()
            raise
    
    def update_user(self, db: Session, user: User, user_update: UserUpdate) -> User:
        """Update user information"""
        try:
            update_data = user_update.dict(exclude_unset=True)
            
            for field, value in update_data.items():
                setattr(user, field, value)
            
            db.commit()
            db.refresh(user)
            
            logger.info(f"Updated user: {user.username}")
            return user
            
        except Exception as e:
            logger.error(f"Error updating user {user.id}: {e}")
            db.rollback()
            raise
    
    def change_password(self, db: Session, user: User, new_password: str):
        """Change user password"""
        try:
            hashed_password = get_password_hash(new_password)
            user.hashed_password = hashed_password
            
            db.commit()
            db.refresh(user)
            
            logger.info(f"Password changed for user: {user.username}")
            
        except Exception as e:
            logger.error(f"Error changing password for user {user.id}: {e}")
            db.rollback()
            raise
    
    def update_last_login(self, db: Session, user: User):
        """Update user's last login time"""
        try:
            user.last_login = datetime.utcnow()
            db.commit()
            db.refresh(user)
        except Exception as e:
            logger.error(f"Error updating last login for user {user.id}: {e}")
            db.rollback()
    
    def authenticate_user(self, db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        try:
            user = self.get_user_by_username(db, username)
            if not user:
                return None
            
            if not verify_password(password, user.hashed_password):
                return None
            
            return user
            
        except Exception as e:
            logger.error(f"Error authenticating user {username}: {e}")
            return None
    
    def get_current_user(self, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
        """Get current authenticated user from token"""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            username: str = payload.get("sub")
            if username is None:
                raise credentials_exception
            token_data = TokenData(username=username)
        except JWTError:
            raise credentials_exception
        
        user = self.get_user_by_username(db, username=token_data.username)
        if user is None:
            raise credentials_exception
        
        return user
    
    def get_active_users(self, db: Session) -> list[User]:
        """Get all active users"""
        try:
            return db.query(User).filter(User.is_active == True).all()
        except Exception as e:
            logger.error(f"Error getting active users: {e}")
            return []
    
    def deactivate_user(self, db: Session, user: User):
        """Deactivate a user account"""
        try:
            user.is_active = False
            db.commit()
            db.refresh(user)
            
            logger.info(f"Deactivated user: {user.username}")
            
        except Exception as e:
            logger.error(f"Error deactivating user {user.id}: {e}")
            db.rollback()
            raise
    
    def activate_user(self, db: Session, user: User):
        """Activate a user account"""
        try:
            user.is_active = True
            db.commit()
            db.refresh(user)
            
            logger.info(f"Activated user: {user.username}")
            
        except Exception as e:
            logger.error(f"Error activating user {user.id}: {e}")
            db.rollback()
            raise
    
    def get_user_stats(self, db: Session) -> dict:
        """Get user statistics"""
        try:
            total_users = db.query(User).count()
            active_users = db.query(User).filter(User.is_active == True).count()
            superusers = db.query(User).filter(User.is_superuser == True).count()
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "inactive_users": total_users - active_users,
                "superusers": superusers
            }
            
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {
                "total_users": 0,
                "active_users": 0,
                "inactive_users": 0,
                "superusers": 0
            }
