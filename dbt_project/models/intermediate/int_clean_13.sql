-- Intermediate model: Clean 13
-- Tableau Prep Node ID: c576b405-a946-473d-8b56-a0c79969ffd4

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
