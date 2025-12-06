-- Intermediate model: Clean 24
-- Tableau Prep Node ID: aeb3c2c3-f080-4ae7-aa96-ccebc4012dfe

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
