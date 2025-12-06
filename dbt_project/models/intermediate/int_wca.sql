-- Intermediate model: wca
-- Tableau Prep Node ID: e9d29541-ea7b-43d7-a63d-d6129a6fe12e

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
