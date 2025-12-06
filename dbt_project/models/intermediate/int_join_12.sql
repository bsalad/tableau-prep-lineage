-- Intermediate model: Join 12
-- Tableau Prep Node ID: 6242bf49-13d8-40e1-8c81-5a71e1bfe9f3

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
