-- Intermediate model: calc. hours
-- Tableau Prep Node ID: e0f101c9-5143-481d-9b02-518b9f352115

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
