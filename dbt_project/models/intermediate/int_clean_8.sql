-- Intermediate model: Clean 8
-- Tableau Prep Node ID: cda43765-3b75-45d2-b8e0-656ee7fe4daa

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
