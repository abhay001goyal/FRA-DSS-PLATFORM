-- Initialize PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create spatial reference systems if needed
-- (PostGIS comes with many built-in, but we can add custom ones if needed)