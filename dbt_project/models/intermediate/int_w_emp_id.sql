-- Intermediate model: w/ Emp ID
-- Tableau Prep Node ID: a7ca63e4-bb63-4a04-9e4e-bed9945a2a8b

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
