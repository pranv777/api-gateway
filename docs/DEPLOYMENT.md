# Free deployment: Render + Neon + Upstash

Use one **Free Render web service** with **Neon Free PostgreSQL** and **Upstash Free Redis**.
All Render build, startup, and environment configuration is in the root `render.yaml`.
Render uses its native Python runtime; no deployment Dockerfile or startup helper is needed.

## Deploy

1. Create a Free PostgreSQL project at [Neon](https://neon.com) and copy its direct
   connection URL. The application accepts `postgresql://` URLs and configures TLS for Neon.
2. Create a Free Redis database at [Upstash](https://upstash.com) and copy its native
   TCP/TLS `rediss://` connection URL using database `/0`. Use the Redis URL, not the REST URL.
3. Push the project to GitHub. In Render, select **New → Blueprint** and connect the repository.
4. Render reads `render.yaml`. Confirm the single web service uses the **Free** plan.
5. Supply `DATABASE_URL` (Neon) and `REDIS_URL` (Upstash) when prompted, then deploy.
   The Blueprint generates `JWT_SECRET` automatically. Keep it stable across redeploys.

Choose nearby regions for the three services to reduce network latency. Keep each service
on its free plan and monitor its usage allowances. The Blueprint does not create databases.

Render provides HTTPS, the public hostname, and the listening port. The inline startup command
runs Alembic migrations, then starts the gateway and the products/orders demo APIs. The demo
APIs listen only on localhost. If any process exits, the service stops so Render can restart it.
Migration failure prevents startup.

## Verify

Open `https://YOUR-SERVICE.onrender.com/docs` and follow the README examples using that base URL.
Check `/ready` manually to verify database tables and Redis connectivity. Render's automatic
health check uses `/health`, which does not send Redis commands.

The allowed hosts are set from Render's public hostname plus localhost in `render.yaml`.
If you add a custom domain, include it in that command's allowed-host list.

## Demo limitations

- The three processes share one Free web service and restart together. Product/order records
  are shared demo data and reset on restart. PostgreSQL stores users, API keys, and request logs.
- Free services can sleep or pause; expect cold starts. Database storage and Redis commands
  count toward provider allowances. This setup is intended for a low-traffic portfolio demo.
- Keep credentials in Render's environment settings. Local `.env` files are for local development.
- Run tests and benchmarks locally. Published benchmark numbers describe local Docker performance.

## Local Docker

The local setup still runs the gateway, upstreams, PostgreSQL, and Redis in separate containers:

```sh
# First copy .env.example to .env and configure its credentials.
docker compose up -d --build
docker compose run --rm migrate
```

Run integration tests using the local Docker setup:

```sh
docker compose run --build --rm test
```

Tests use the separate `gateway_test` PostgreSQL database and Redis database 15.

Dependencies are pinned in `gateway/constraints.txt`. CI runs lint, formatting, type checks,
migrations, and tests, and builds the local gateway image. Docker builds use the repository root
as their context. No local Docker configuration is needed by Render.
