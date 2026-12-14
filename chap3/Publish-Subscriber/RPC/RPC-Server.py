import threading

import pika

connection = pika.Connection(pika.ConnectionParameters(host="localhost"))
channel = connection.channel()

# Declare the shared request queue
channel.queue_declare(queue="rpc_queue",durable=True)

# The function to be called
def fact(n):
    if n == 0 or n==1:
        return 1
    else:
        return n*fact(n-1)

# Handle the request
def on_request(ch, method, props, body):
    n = int(body)
    print(f">> Computing fact({n})")
    response = fact(n)

    # Publish the result directly to the client's reply_to queue
    ch.basic_publish(
        exchange="",
        routing_key=props.reply_to,
        properties=pika.BasicProperties(correlation_id=props.correlation_id), # correlation_id helps to identify the request
        body=str(response),
    )
    # Acknowledge the middleware that the request has been processed
    ch.basic_ack(delivery_tag=method.delivery_tag)

# Fair dispatch: make a load balance
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue="rpc_queue", on_message_callback=on_request)

print("Awaiting for RPC requests")

stop_event = threading.Event()
try:
    stop_event.wait()
except KeyboardInterrupt:
    connection.close()
