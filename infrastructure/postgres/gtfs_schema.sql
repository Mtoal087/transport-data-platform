
-- ============================================
-- GTFS STATIC TABLES
-- ============================================

create table if not exists raw.gtfs_feed_versions (
    feed_version_id integer generated always as identity primary KEY,
    pipeline_run_id UUID not null references raw.pipeline_runs(pipeline_run_id),
    source_url text not null,
    file_checksum text not null,
    downloaded_at TIMESTAMPTZ not null default now(),
    loaded_at TIMESTAMPTZ,
    status varchar(10) not null default 'DOWNLOADED'
        check (status in ('DOWNLOADED','LOADING','LOADED','FAILED'))
);

CREATE TABLE IF NOT EXISTS raw.gtfs_agency ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    agency_id VARCHAR(100) not null,
    agency_name TEXT NOT NULL,
    agency_url TEXT NOT NULL,
    agency_timezone VARCHAR(100) NOT NULL,
    agency_lang VARCHAR(10),
    agency_phone VARCHAR(50),
    agency_email TEXT,
    agency_fare_url TEXT,
    PRIMARY KEY (feed_version_id, agency_id)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_routes ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    route_id VARCHAR(100) not null,
    agency_id VARCHAR(100),
    route_type SMALLINT NOT NULL,
    route_color VARCHAR(6),
    route_long_name TEXT,
    route_short_name TEXT,
    route_text_color VARCHAR(6),
    primary key (feed_version_id, route_id),
    FOREIGN KEY (feed_version_id, agency_id) REFERENCES raw.gtfs_agency(feed_version_id, agency_id)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_stops (
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    stop_id VARCHAR(100) not null,
    stop_code VARCHAR(100),
    stop_name TEXT,
    stop_desc TEXT,
    wheelchair_boarding SMALLINT,
    stop_lat DOUBLE PRECISION NOT NULL,
    stop_lon DOUBLE PRECISION NOT NULL,
    primary key (feed_version_id, stop_id)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_trips ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    trip_id VARCHAR(100) not null,
    route_id VARCHAR(100) NOT NULL,
    service_id VARCHAR(100) NOT NULL,
    trip_headsign TEXT,
    direction_id SMALLINT,
    block_id VARCHAR(100),
    shape_id VARCHAR(100),
    wheelchair_accessible SMALLINT,
    primary key (feed_version_id, trip_id),
    FOREIGN KEY (feed_version_id, route_id) REFERENCES raw.gtfs_routes(feed_version_id, route_id)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_calendar ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    service_id VARCHAR(100) not null,
    monday SMALLINT NOT NULL,
    tuesday SMALLINT NOT NULL,
    wednesday SMALLINT NOT NULL,
    thursday SMALLINT NOT NULL,
    friday SMALLINT NOT NULL,
    saturday SMALLINT NOT NULL,
    sunday SMALLINT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    primary key (feed_version_id, service_id)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_calendar_dates ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    service_id VARCHAR(100) NOT NULL,
    date DATE NOT NULL,
    exception_type SMALLINT NOT NULL,
    PRIMARY KEY (feed_version_id, service_id, date)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_shapes (
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    shape_id VARCHAR(100) NOT NULL,
    shape_pt_sequence INTEGER NOT NULL,
    shape_pt_lat DOUBLE PRECISION NOT NULL,
    shape_pt_lon DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (feed_version_id, shape_id, shape_pt_sequence)
);

CREATE TABLE IF NOT EXISTS raw.gtfs_stop_times ( 
    feed_version_id integer not null references raw.gtfs_feed_versions(feed_version_id),
    trip_id VARCHAR(100) NOT NULL,
    stop_sequence INTEGER NOT NULL,
    stop_id VARCHAR(100) NOT NULL,
    arrival_time VARCHAR(16),
    departure_time VARCHAR(16),
    pickup_type SMALLINT,
    drop_off_type SMALLINT,
    timepoint SMALLINT,
    shape_dist_traveled NUMERIC,
    PRIMARY KEY (feed_version_id, trip_id, stop_sequence),
    FOREIGN key (feed_version_id, trip_id) references raw.gtfs_trips(feed_version_id, trip_id),
    FOREIGN key (feed_version_id, stop_id) references raw.gtfs_stops(feed_version_id, stop_id)
);

-- ============================================
-- INDEXES
-- ============================================

CREATE INDEX IF NOT EXISTS idx_gtfs_routes_agency_id
    ON raw.gtfs_routes(feed_version_id, agency_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_trips_route_id
    ON raw.gtfs_trips(feed_version_id, route_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_trips_service_id
    ON raw.gtfs_trips(feed_version_id, service_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_stop_times_stop_id
    ON raw.gtfs_stop_times(feed_version_id, stop_id);

CREATE INDEX IF NOT EXISTS idx_gtfs_shapes_shape_id
    ON raw.gtfs_shapes(feed_version_id, shape_id);
