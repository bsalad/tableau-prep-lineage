-- Intermediate model: Clean 23
-- Tableau Prep Node ID: 0650805f-9006-406f-a0a0-dad5e0d986c2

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
