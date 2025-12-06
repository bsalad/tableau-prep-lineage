-- Mart model: FTE with PiC
-- Tableau Prep Output

{{
    config(
        materialized='table',
        tags=['marts']
    )
}}

with final as (
    -- TODO: Reference upstream model
    select * from {{ ref('upstream_model') }}
)

select * from final
