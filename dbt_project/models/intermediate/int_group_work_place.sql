-- Intermediate model: Group work place
-- Tableau Prep Node ID: 06ca6e0b-b359-4374-9cd6-8e31b59d25d6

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
