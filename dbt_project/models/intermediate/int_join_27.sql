-- Intermediate model: Join 27
-- Tableau Prep Node ID: 060826ae-19d0-4a7a-b1b2-c604a3469633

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
