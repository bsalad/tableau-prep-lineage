-- Intermediate model: Join 11
-- Tableau Prep Node ID: 3d77f4b9-0719-43b0-b0b9-f85fbc59eadc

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
