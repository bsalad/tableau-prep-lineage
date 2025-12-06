-- Intermediate model: Aggregate 2
-- Tableau Prep Node ID: a4bd0f40-0b1a-4e07-93c9-9e6f59172cb1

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
