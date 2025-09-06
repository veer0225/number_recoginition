-- Initialize ANPR Database
-- This script runs when the PostgreSQL container starts for the first time

-- Create database if it doesn't exist
-- (This is handled by POSTGRES_DB environment variable)

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
-- (These will be created after the tables are created by SQLAlchemy)

-- Set timezone
SET timezone = 'UTC';
