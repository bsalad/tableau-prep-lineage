-- Intermediate model: Clean 21
-- Tableau Prep Node ID: 4eca7421-8dab-4120-b3ae-887490c356c6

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
