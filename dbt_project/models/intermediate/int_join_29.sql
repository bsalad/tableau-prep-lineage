-- Intermediate model: Join 29
-- Tableau Prep Node ID: e0fa537d-8c92-4203-857f-9af5c0e01aa0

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
