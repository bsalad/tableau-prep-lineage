-- Intermediate model: Clean 19
-- Tableau Prep Node ID: 1d416b32-89af-4a28-94d0-c98a4559fbd5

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
