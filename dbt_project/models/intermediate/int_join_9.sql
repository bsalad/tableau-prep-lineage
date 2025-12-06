-- Intermediate model: Join 9
-- Tableau Prep Node ID: 6f28f83e-6147-48d8-83d1-7eb8508c3db2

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
