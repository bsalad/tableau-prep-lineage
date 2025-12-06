-- Intermediate model: Clean 27
-- Tableau Prep Node ID: c5ad5e4f-2423-45a4-b9a6-46e027b48d9f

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
