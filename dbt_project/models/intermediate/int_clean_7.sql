-- Intermediate model: Clean 7
-- Tableau Prep Node ID: 5a9cf301-98c4-4aea-bfb4-6281c539c87b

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
