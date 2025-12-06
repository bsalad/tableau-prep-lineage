-- Intermediate model: Clean 12
-- Tableau Prep Node ID: 37394d63-636e-4ce0-834d-2029df3d71ba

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
