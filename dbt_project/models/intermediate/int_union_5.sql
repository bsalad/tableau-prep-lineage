-- Intermediate model: Union 5
-- Tableau Prep Node ID: cc037bc3-c05b-497b-81c4-cdf7c38a4c44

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
