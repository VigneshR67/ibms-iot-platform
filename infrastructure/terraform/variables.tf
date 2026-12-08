variable "aws_region" {
  description = "AWS region for the IoT platform"
  type        = string
  default     = "ap-southeast-1"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "ibms-iot-platform"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "telemetry_topic" {
  description = "MQTT telemetry topic filter"
  type        = string
  default     = "ibms/devices/+/telemetry"
}

variable "existing_iot_thing_name" {
  description = "Name of the existing IoT Thing"
  type        = string
  default     = "TEMP-001"
}

variable "iot_thing_name" {
  description = "AWS IoT Thing name"
  type        = string
  default     = "IBMS-TEMP-001"
}

variable "device_id" {
  description = "Unique device identifier"
  type        = string
  default     = "TEMP-001"
}