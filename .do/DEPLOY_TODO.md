# Deploy TODO

This file was auto-generated. Follow the steps below to deploy your app on DigitalOcean App Platform.

## 1. Authorize GitHub

Ensure your DigitalOcean account has access to the GitHub repository:
- Repository: `MrDiggles2/sample-cdk-app`
- Branch: `do-deploy-app-platform-1773767741`

## 2. Set Environment Variables

The following environment variables have been configured in `.do/app.yaml`. Variables marked with **(secret)** must be set to real values in the App Platform console before deploying.

**Auto-configured (no action needed):**
- `DATABASE_URL` — bound to the app database

**api** (`api`):
- `DB_USER` (default: `postgres`)
- `DB_PASSWORD` **(secret — set before deploying)**
- `DB_HOST` (default: `localhost`)
- `DB_PORT` (default: `5432`)
- `DB_NAME` (default: `counter_db`)

## 3. Database

A dev database (engine: PG) will be created with your app.
For production workloads, consider upgrading to a managed database cluster.

## 4. Deploy

**Option A:** Merge the pull request to trigger automatic deployment.

**Option B:** Deploy manually using the DigitalOcean CLI:

```bash
doctl apps create --spec .do/app.yaml
```

To update an existing app:

```bash
doctl apps update <app-id> --spec .do/app.yaml
```
