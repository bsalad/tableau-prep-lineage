-- Intermediate model: remove_duplicate_columns
-- Tableau Prep Node ID: ce201ab7-ec50-4144-871a-36f96b4ff546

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
