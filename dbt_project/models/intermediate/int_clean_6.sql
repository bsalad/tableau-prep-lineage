-- Intermediate model: Clean 6
-- Tableau Prep Node ID: 35317e88-b1d4-495a-ac74-22960a47e1f7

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
