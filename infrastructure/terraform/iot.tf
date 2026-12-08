resource "aws_iot_thing" "device" {
  name = var.iot_thing_name

  attributes = {
    device_type = "temperature_sensor"
    environment = var.environment
    device_id   = var.device_id
  }


}

resource "aws_iot_certificate" "device" {
  csr = file(
    "${path.module}/../../device-simulator/certs/device.csr"
  )

  active = true
}

resource "aws_iot_thing_principal_attachment" "device" {
  thing     = aws_iot_thing.device.name
  principal = aws_iot_certificate.device.arn
}

resource "aws_iot_policy_attachment" "device" {
  policy = aws_iot_policy.device.name
  target = aws_iot_certificate.device.arn
}