-- Intermediate model: Clean 14
-- Tableau Prep Node ID: d31a602c-def9-4774-a501-a4ff7ae706a6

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
