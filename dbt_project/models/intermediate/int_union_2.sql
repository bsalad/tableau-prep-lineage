-- Intermediate model: Union 2
-- Tableau Prep Node ID: 09b89863-9f04-4293-94f3-fd09df146108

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
