-- Intermediate model: calc_weighted target hours
-- Tableau Prep Node ID: 28dd0cd2-afdc-466c-9e1e-2637a6eb0d49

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
