-- Intermediate model: Union 3
-- Tableau Prep Node ID: d0e5e8f6-84d6-4c7c-a10a-11f46057415b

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
