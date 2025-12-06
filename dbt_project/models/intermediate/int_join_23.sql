-- Intermediate model: Join 23
-- Tableau Prep Node ID: 4138d4db-4d9a-4695-9bc2-f038acf1c9d4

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
