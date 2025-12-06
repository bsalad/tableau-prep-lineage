-- Intermediate model: Clean 25
-- Tableau Prep Node ID: 48d70d51-591d-45c6-92b5-8f578fc22cab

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
