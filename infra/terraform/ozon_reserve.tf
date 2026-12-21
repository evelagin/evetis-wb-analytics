# ═══════════════════════════════════════════════════════════════════════
# Ozon: резервный прогон рекламы по SKU (21.12.2026, по решению владельца).
#
# Зачем. Юнитка Ozon закрывает сутки, только если за них есть прогон OK у finance_accrual,
# fbo_postings и ads_sku_daily (cloud/src/loaders/unitka/ozon/ozon_lifecycle.ts,
# OZON_COVERAGE_ENTITIES). Реклама по SKU грузится раз в сутки (ozon-daily, 06:30 МСК): если
# асинхронный отчёт Performance API утром не получен, сутки ждали следующего утра. 18.12 и
# 21.12.2026 — именно так.
#
# Что делает. Отдельный job с тем же образом и той же identity, что ozon-runtime-daily, но
# ENTITIES=ads_sku_daily и SKIP_IF_OK_TODAY=1: если сегодня реклама уже загружена со статусом OK,
# прогон выходит с 0 и не трогает ни API, ни журнал (pipelines/ozon/runtime/main.py). Окна —
# 09:00 (до Юнитки Ozon в 10:00) и 12:00 (до резервной Юнитки Ozon в 13:00, ozon_unitka.tf).
#
# 🔴 Намеренно ВНЕ local.ozon_jobs. Контракты ozon_jobs (pipelines/ozon/tests/
# test_deployment_contract.py, tools/tenancy/ozon_contract.py) требуют, чтобы каждая сущность
# принадлежала ровно одному job, и задают набор job'ов арендатора. Резерв — повтор той же
# сущности с тем же окном ретроспективы, а не новая каденция; арендаторам он не раздаётся.
#
# Планировщик — v2 :run БЕЗ тела, как у остальных Ozon-расписаний (см. ozon_ingestion.tf:
# overrides требуют run.jobs.runWithOverrides — инцидент P0 2026-09-04).
# Образ продвигается gcloud (ignore_changes), здесь — digest на момент создания.
# ═══════════════════════════════════════════════════════════════════════

locals {
  # b7ec05e8 (ветка Ozon runtime fix/ozon-ads-sku-queue-1221): надстройка над 3c3de037,
  # заменены common.py / entities.py / main.py — ожидание очереди отчётов и SKIP_IF_OK_TODAY.
  ozon_runtime_reserve_image = "europe-west1-docker.pkg.dev/project-fa311fc0-4d87-4781-986/cloud-run-source-deploy/ozon-runtime-ingest@sha256:d3e0b6ac54283aab8d1584f251f1cf416e4d74a4b29edf7f4a3d7c044d53b240"
}

resource "google_cloud_run_v2_job" "ozon_runtime_reserve" {
  name                = "ozon-runtime-reserve"
  location            = var.region
  deletion_protection = false

  template {
    labels = {
      domain = "ozon"
      stage  = "ads-sku-reserve"
    }

    template {
      service_account = local.ozon_ingestion_sa
      # Как у ozon-runtime-daily: повтор задачи внутри execution писал бы вторую строку журнала.
      max_retries = 0
      timeout     = "3600s"
      containers {
        image = local.ozon_runtime_reserve_image
        dynamic "env" {
          for_each = merge(local.ozon_common_env, {
            ENTITIES         = "ads_sku_daily"
            SKIP_IF_OK_TODAY = "1"
          })
          content {
            name  = env.key
            value = env.value
          }
        }
        resources {
          limits = {
            cpu    = "1000m"
            memory = "2Gi"
          }
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].template[0].containers[0].image,
      client,
      client_version,
    ]
  }
  depends_on = [google_project_service.enabled]
}

resource "google_cloud_run_v2_job_iam_member" "ozon_scheduler_invoke_reserve" {
  location = var.region
  name     = google_cloud_run_v2_job.ozon_runtime_reserve.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${local.ozon_scheduler_sa}"
}

resource "google_cloud_scheduler_job" "ozon_runtime_reserve" {
  name      = "ozon-ads-reserve"
  region    = var.region
  schedule  = "0 9,12 * * *"
  time_zone = "Europe/Moscow"

  retry_config {
    retry_count = 0
  }

  http_target {
    http_method = "POST"
    uri         = "${local.run_v2_base}/${google_cloud_run_v2_job.ozon_runtime_reserve.name}:run"
    oauth_token {
      service_account_email = local.ozon_scheduler_sa
    }
    # message_body не задан — тело пустое.
  }

  lifecycle {
    ignore_changes = [paused]
  }
  depends_on = [google_project_service.enabled]
}
