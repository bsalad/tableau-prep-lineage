-- Intermediate model: start: is contract start also entry date
-- Tableau Prep Node ID: 0e52fc52-4062-4870-a303-050ecc99b38f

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
