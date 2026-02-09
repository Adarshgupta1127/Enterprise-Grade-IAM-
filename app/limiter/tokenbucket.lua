-- Atomic Token Bucket: single round-trip for multi-tier defense
local key = KEYS[1]
local now = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local refill_rate = tonumber(ARGV[3])
local ttl = tonumber(ARGV[4])

local data = redis.call("HMGET", key, "tokens", "last_refill")
local tokens = tonumber(data[1])
local last_refill = tonumber(data[2])

if not tokens then
  tokens = capacity
  last_refill = now
end

local delta = now - last_refill
tokens = math.min(capacity, tokens + delta * refill_rate)

if tokens < 1 then
  redis.call("HSET", key, "tokens", tokens, "last_refill", last_refill)
  redis.call("EXPIRE", key, ttl)
  return 0
end

tokens = tokens - 1
redis.call("HSET", key, "tokens", tokens, "last_refill", now)
redis.call("EXPIRE", key, ttl)
return 1
