-- Intermediate model: Aggregate 7
-- Tableau Prep Node ID: c2200210-e00b-4056-86e6-12da99025c6f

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
