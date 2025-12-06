-- Intermediate model: Union 6
-- Tableau Prep Node ID: 73d96bb4-87d4-4bde-a97d-bf5b990c2ec8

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
