-- Intermediate model: Clean 26
-- Tableau Prep Node ID: fb25628c-2b46-4ec6-8723-deb1e024a775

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
