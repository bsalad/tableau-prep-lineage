-- Intermediate model: Clean 18
-- Tableau Prep Node ID: f6dcaa16-f721-438c-8371-495391a15162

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
