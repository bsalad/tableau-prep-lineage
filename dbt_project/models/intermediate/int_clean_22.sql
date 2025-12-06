-- Intermediate model: Clean 22
-- Tableau Prep Node ID: 88e230eb-e7c7-4b75-8ce4-9b1d6933abf3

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
