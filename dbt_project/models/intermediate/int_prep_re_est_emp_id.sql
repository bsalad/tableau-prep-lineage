-- Intermediate model: prep re-est EMp_ID
-- Tableau Prep Node ID: c4e47b2e-24db-4590-b226-2c6e5cf85b80

{{
    config(
        materialized='view',
        tags=['intermediate']
    )
}}

with source_data as (
    -- TODO: Reference upstream model
    select * from {{ ref('upstream_model') }}
)

select * from source_data
