# ============================================================================
# FBS WB — сборочные задания, их статусы и остатки на складах продавца («Муравей»).
#
# ТОЛЬКО ЧТЕНИЕ WB (F-18): токен WB_TOKEN_REPORTS с признаком «Только чтение» (загрузчик
# отказывается работать с другим) и белый список методов в cloud/src/loaders/fbs/wbApi.ts.
# Доступ sa-loaders-prod к секрету уже выдан в secrets.tf.
#
# Порядок: apply (таблицы, Job, расписание НА ПАУЗЕ) → ручной запуск и сверка с кабинетом →
# снятие паузы. Образ Job'а ведётся отдельной командой по digest, Terraform его не трогает.
# ============================================================================

locals {
  fbs_env = {
    LOADER_NAME         = "fbs"
    WB_MARKETPLACE_HOST = "https://marketplace-api.wildberries.ru"
    WB_FBS_SECRET       = "WB_TOKEN_REPORTS"
    FBS_LOOKBACK_DAYS   = "30"
  }

  fbs_order_columns = [
    { name = "order_id", type = "INT64", mode = "REQUIRED", description = "Номер сборочного задания WB" },
    { name = "srid", type = "STRING", mode = "REQUIRED", description = "rid задания = srid заказа, продажи и строки финотчёта" },
    { name = "created_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "order_date_msk", type = "DATE", mode = "REQUIRED" },
    { name = "nm_id", type = "INT64", mode = "REQUIRED" },
    { name = "chrt_id", type = "INT64", mode = "REQUIRED" },
    { name = "vendor_code", type = "STRING" },
    { name = "barcode", type = "STRING" },
    { name = "warehouse_id", type = "INT64", mode = "REQUIRED" },
    { name = "warehouse_name", type = "STRING" },
    { name = "office_id", type = "INT64" },
    { name = "delivery_type", type = "STRING" },
    { name = "price_rub", type = "NUMERIC", description = "price WB / 100, в валюте заказа" },
    { name = "converted_price_rub", type = "NUMERIC", description = "convertedPrice WB / 100, в валюте страны продавца" },
    { name = "is_zero_order", type = "BOOL", description = "Заказ на нулевой остаток" },
    { name = "supply_id", type = "STRING" },
    { name = "supply_created_at", type = "TIMESTAMP" },
    { name = "supply_closed_at", type = "TIMESTAMP", description = "Поставка передана в доставку (кнопка продавца), не приёмка WB" },
    { name = "supply_scan_at", type = "TIMESTAMP", description = "scanDt WB; на 17.12.2026 пуст у всех поставок" },
    { name = "supplier_status", type = "STRING", mode = "REQUIRED" },
    { name = "wb_status", type = "STRING", mode = "REQUIRED" },
    { name = "observed_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "run_id", type = "STRING", mode = "REQUIRED" },
  ]
}

resource "google_bigquery_table" "wb_fbs_orders" {
  dataset_id          = var.raw_dataset
  table_id            = "RAW_WB_FBS_ORDERS"
  deletion_protection = true
  description         = "FBS WB: одна строка на сборочное задание, последнее известное состояние"
  schema = jsonencode(concat(local.fbs_order_columns, [
    { name = "first_seen_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "status_since", type = "TIMESTAMP", mode = "REQUIRED", description = "Первый прогон, увидевший текущую пару статусов" },
  ]))
  clustering = ["nm_id", "order_date_msk"]
}

resource "google_bigquery_table" "wb_fbs_orders_stage" {
  dataset_id          = var.raw_dataset
  table_id            = "RAW_WB_FBS_ORDERS__STAGE"
  deletion_protection = false
  schema              = jsonencode(local.fbs_order_columns)
}

resource "google_bigquery_table" "wb_fbs_order_status_log" {
  dataset_id          = var.raw_dataset
  table_id            = "RAW_WB_FBS_ORDER_STATUS_LOG"
  deletion_protection = true
  description         = "FBS WB: смены статусов. Момент смены лежит между prev_observed_at и observed_at"
  schema = jsonencode([
    { name = "order_id", type = "INT64", mode = "REQUIRED" },
    { name = "srid", type = "STRING", mode = "REQUIRED" },
    { name = "supplier_status", type = "STRING", mode = "REQUIRED" },
    { name = "wb_status", type = "STRING", mode = "REQUIRED" },
    { name = "prev_supplier_status", type = "STRING" },
    { name = "prev_wb_status", type = "STRING" },
    { name = "prev_observed_at", type = "TIMESTAMP", description = "NULL — первое наблюдение задания" },
    { name = "observed_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "run_id", type = "STRING", mode = "REQUIRED" },
  ])
  clustering = ["order_id"]
}

resource "google_bigquery_table" "wb_fbs_stocks" {
  dataset_id          = var.raw_dataset
  table_id            = "RAW_WB_FBS_STOCKS"
  deletion_protection = true
  description         = "FBS WB: снимки остатков, выставленных на складах продавца (не физический остаток ФФ)"
  schema = jsonencode([
    { name = "snapshot_id", type = "STRING", mode = "REQUIRED" },
    { name = "observed_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "snapshot_date_msk", type = "DATE", mode = "REQUIRED" },
    { name = "warehouse_id", type = "INT64", mode = "REQUIRED" },
    { name = "warehouse_name", type = "STRING" },
    { name = "chrt_id", type = "INT64", mode = "REQUIRED" },
    { name = "nm_id", type = "INT64" },
    { name = "barcode", type = "STRING" },
    { name = "amount", type = "INT64", mode = "REQUIRED" },
    { name = "run_id", type = "STRING", mode = "REQUIRED" },
  ])
  time_partitioning {
    type  = "DAY"
    field = "snapshot_date_msk"
  }
  clustering = ["nm_id", "warehouse_id"]
}

resource "google_bigquery_table_iam_member" "prod_write_wb_fbs" {
  for_each = {
    orders = google_bigquery_table.wb_fbs_orders.table_id
    stage  = google_bigquery_table.wb_fbs_orders_stage.table_id
    log    = google_bigquery_table.wb_fbs_order_status_log.table_id
    stocks = google_bigquery_table.wb_fbs_stocks.table_id
  }
  dataset_id = var.raw_dataset
  table_id   = each.value
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.loaders_prod.email}"
}

resource "google_cloud_run_v2_job" "wb_fbs_prod" {
  name                = "wb-fbs-prod"
  location            = var.region
  deletion_protection = false

  template {
    template {
      service_account = google_service_account.loaders_prod.email
      max_retries     = 0
      timeout         = "600s"
      containers {
        image = var.container_image
        args  = ["fbs"]
        dynamic "env" {
          for_each = merge(local.common_env, local.fbs_env, local.deploy_managed_env, { ENVIRONMENT = "prod" })
          content {
            name  = env.key
            value = env.value
          }
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].template[0].containers[0].image,
      template[0].template[0].containers[0].env,
      client,
      client_version,
    ]
  }
  depends_on = [google_project_service.enabled, google_bigquery_table_iam_member.prod_write_wb_fbs]
}

resource "google_cloud_run_v2_job_iam_member" "scheduler_wb_fbs_prod_invoke" {
  location = var.region
  name     = google_cloud_run_v2_job.wb_fbs_prod.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.scheduler_prod.email}"
}

resource "google_cloud_scheduler_job" "wb_fbs_prod" {
  name      = "wb-fbs-prod"
  region    = var.region
  schedule  = "25 * * * *"
  time_zone = "Europe/Moscow"
  paused    = true

  retry_config {
    retry_count = 0
  }

  http_target {
    http_method = "POST"
    uri         = "${local.run_v2_base}/${google_cloud_run_v2_job.wb_fbs_prod.name}:run"
    oauth_token {
      service_account_email = google_service_account.scheduler_prod.email
    }
  }

  lifecycle {
    ignore_changes = [paused]
  }
  depends_on = [google_project_service.enabled]
}
