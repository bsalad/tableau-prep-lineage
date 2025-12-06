-- Intermediate model: Check Bestand
-- Tableau Prep Node ID: 2ea6b687-b81b-45c7-82f9-34a947c96033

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
