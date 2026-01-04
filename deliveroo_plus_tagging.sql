-- Group 3 : Hadiqa JAVAID, Nicholas DOLLET, Yu Tung CHENG, Nayé KANOUTE

-- First we need to write the query to create the new table with enriched subscription tagging
CREATE TABLE `head-of-data-2.group_3.enriched_synthetic_deliveroo_plus_dataset` AS 

-- Then, we need to use the base table from where we will be manipulating data,
--  which in this case is the synthetic_deliveroo_plus_dataset table. So we set this table as the ‘base’ table.
WITH base AS (
 SELECT
   merchant_name,
   id_customer_synth,
   order_datetime_synth,
   is_free_delivery,
 FROM `head-of-data-2.group_3.synthetic_deliveroo_plus_dataset`
),

-- Then we would need to add another column in the table called ‘prev_is_free_delivery’ 
-- to actually detect the windows of subscribed periods. Which was decided on the basis that 
-- where we have at least three ‘1’ in the is_free_delivery column, we consider that the customer is 
-- subscribed. So we need to detect these windows on the basis of each customer. 
-- For that we used LAG function to detect these windows and then we created partitions/windows on the 
-- basis of unique customer ID, so that we have these windows ordered by each customer. 
ordered AS (
 SELECT
   *,
   LAG(is_free_delivery) OVER (
     PARTITION BY id_customer_synth
     ORDER BY order_datetime_synth
   ) AS prev_is_free_delivery
 FROM base
),


-- Next, to identify a potential subscription start, we will create a column ‘is_new_subs_start’ 
-- where we define that a subscription period starts when a free delivery follows a paid one or if 
-- it’s the first order. This will write 1 if the ‘is_free_delivery’ column has 1 which means that 
-- the customer might have made the order when he was subscribed, and it will also look at whether 
-- the ‘is_prev_free_delivery’ is empty or 0. If these two conditions are met, 
-- we identify it as the start of the new subscription. 
starts AS (
 SELECT
   *,
   CASE
     WHEN is_free_delivery = 1
      AND (prev_is_free_delivery IS NULL OR prev_is_free_delivery = 0)
     THEN 1 ELSE 0
   END AS is_new_subs_start
 FROM ordered
),

-- Then we tried to ‘group’ multiple subscription periods into one by giving each period an ID 
-- using the SUM aggregate function that gives a running total over the partitions we created on the
-- basis of each customer's timeline of orders. Every time a new subscription start is detected from 
-- is_new_subs_start column, this counter or sum increases by 1 which ultimately groups all consecutive 
-- free deliveries into one ‘session’ identified by the same subscription_id. Since the counter 
-- SUM(is_new_subs_start) is only increased when the delivery is not free meaning the partition 
-- by each customer has less than 3 consecutive free deliveries, this breaks the session and 
-- then it will look for another such session. 
sessionized AS (
 SELECT
   *,
   SUM(is_new_subs_start) OVER (
     PARTITION BY id_customer_synth
     ORDER BY order_datetime_synth
     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
   ) AS subscription_id
 FROM starts
),


-- Finally, we will calculate the start and end time of each subscription period session where there were
-- atleast 3 or more than 3 consecutive orders with free deliveries. 
-- Using MIN and MAX aggregate functions, we capture the start and end dates of each session of subscriptions 
-- for each customer. 
with_bounds AS (
 SELECT
   *,
   COUNTIF(is_free_delivery = 1) OVER (
  PARTITION BY id_customer_synth, subscription_id
) AS free_delivery_count,
   MIN(order_datetime_synth) OVER (
     PARTITION BY id_customer_synth, subscription_id
   ) AS session_start_datetime,
   MAX(order_datetime_synth) OVER (
     PARTITION BY id_customer_synth, subscription_id
   ) AS session_end_datetime
 FROM sessionized
)


-- Lastly, we organize the information in a way to only select what to show. 
-- For each order, we flagged whether it was made during a subscription or not. 
-- If is_free_delivery = 1, it is considered a part of subscription otherwise not. 
-- Similarly, if the order was made during the subscription time, we attached the start and end datetimes of 
-- that subscription session.  
SELECT
 merchant_name,
 id_customer_synth,
 order_datetime_synth,
 is_free_delivery,


CASE WHEN is_free_delivery = 1 AND free_delivery_count >= 3
     THEN 1 ELSE 0 END AS is_order_made_during_subscription,
CASE WHEN is_free_delivery = 1 AND free_delivery_count >= 3
     THEN session_start_datetime ELSE NULL END AS current_subs_start_datetime,
CASE WHEN is_free_delivery = 1 AND free_delivery_count >= 3
     THEN session_end_datetime ELSE NULL END AS current_subs_end_datetime


FROM with_bounds;