-- Intermediate model: All other Ent.
-- Tableau Prep Node ID: 77244ac4-396c-4205-beab-0a57909e5a81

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
