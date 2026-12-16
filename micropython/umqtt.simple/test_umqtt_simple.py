import io
import sys


class Socket:
    def __init__(self, read_data=b""):
        self._write_buffer = io.BytesIO()
        self._read_buffer = io.BytesIO(read_data)

    def write(self, buf, length=None):
        if isinstance(buf, str):
            buf = buf.encode()
        if length is None:
            length = len(buf)
        self._write_buffer.write(buf[:length])

    def read(self, n):
        return self._read_buffer.read(n)

    def settimeout(self, timeout):
        pass

    def connect(self, addr):
        pass

    def setblocking(self, blocking):
        pass

    def close(self):
        pass


sys.path.insert(0, "micropython/umqtt.simple")
# ruff: noqa: E402
from umqtt.simple import MQTTClient, MQTTException
import umqtt.simple as umqtt_simple


def make_client(read_data):
    c = MQTTClient(b"cid", "127.0.0.1")
    c.sock = Socket(read_data)
    c.set_callback(lambda topic, msg: None)
    return c


def test_subscribe_short_topic():
    # Remaining Length = 5 + 4 = 9 -> single VBI byte 0x09, pid=1
    c = make_client(b"\x90\x03\x00\x01\x00")
    c.subscribe(b"abcd", qos=0)
    out = c.sock._write_buffer.getvalue()
    assert out[:2] == b"\x82\x09", out
    assert out[2:4] == b"\x00\x01", out
    assert out[4:6] == b"\x00\x04", out
    assert out[6:10] == b"abcd", out
    assert out[10:11] == b"\x00", out


def test_subscribe_long_topic():
    # Remaining Length = 5 + 123 = 128 -> VBI 0x80 0x01
    topic = b"a" * 123
    c = make_client(b"\x90\x03\x00\x01\x00")
    c.subscribe(topic, qos=0)
    out = c.sock._write_buffer.getvalue()
    assert out[:3] == b"\x82\x80\x01", out
    assert out[3:5] == b"\x00\x01", out
    assert out[5:7] == b"\x00\x7b", out
    assert out[7:130] == topic, out
    assert out[130:131] == b"\x00", out


def test_unsubscribe_long_topic():
    # Remaining Length = 4 + 123 = 127 -> still one VBI byte; use 124 for 128
    topic = b"a" * 124
    c = make_client(b"\xb0\x02\x00\x01")
    c.unsubscribe(topic)
    out = c.sock._write_buffer.getvalue()
    assert out[:3] == b"\xa2\x80\x01", out
    assert out[3:5] == b"\x00\x01", out
    assert out[5:7] == b"\x00\x7c", out
    assert out[7:131] == topic, out


def test_publish_utf8():
    topic = "t/\u00e9"
    msg = "\u00b0F"
    for topic_arg in (topic, topic.encode()):
        for msg_arg in (msg, msg.encode()):
            for qos in (0, 1):
                c = make_client(b"\x40\x02\x00\x01")
                c.publish(topic_arg, msg_arg, retain=True, qos=qos)
                c.publish(b"t", b"F")
                expected = (
                    b"\x33\x0b\x00\x04t/\xc3\xa9\x00\x01\xc2\xb0F"
                    if qos
                    else b"\x31\x09\x00\x04t/\xc3\xa9\xc2\xb0F"
                )
                out = c.sock._write_buffer.getvalue()
                assert out == expected + b"\x30\x04\x00\x01tF", out


def test_publish_bytes():
    for msg in (b"", b"\x00\xff", bytearray(b"\x00\xff"), memoryview(b"\x00\xff")):
        c = make_client(b"")
        c.publish(b"t", msg)
        out = c.sock._write_buffer.getvalue()
        assert out == b"\x30" + bytes((3 + len(msg),)) + b"\x00\x01t" + bytes(msg), out
    c = make_client(b"")
    c.publish("t", "")
    assert c.sock._write_buffer.getvalue() == b"\x30\x03\x00\x01t"


def test_subunsub_utf8():
    topic = "\u00e9" * 62
    for topic_arg in (topic, topic.encode()):
        c = make_client(b"\x90\x03\x00\x01\x01\xb0\x02\x00\x02")
        c.subscribe(topic_arg, qos=1)
        c.unsubscribe(topic_arg)
        out = c.sock._write_buffer.getvalue()
        expected = b"\x82\x81\x01\x00\x01\x00\x7c" + topic.encode() + b"\x01"
        expected += b"\xa2\x80\x01\x00\x02\x00\x7c" + topic.encode()
        assert out == expected, out


class FakeSocketMod:
    def __init__(self, sock):
        self._sock = sock

    def socket(self, *a, **k):
        return self._sock

    def getaddrinfo(self, *a, **k):
        return [(None, None, None, None, ("127.0.0.1", 1883))]


def _patch_mqtt_socket(sock):
    orig = umqtt_simple.socket
    umqtt_simple.socket = FakeSocketMod(sock)
    return orig


def _restore_mqtt_socket(orig):
    umqtt_simple.socket = orig


def test_connect_ok():
    sock = Socket(b"\x20\x02\x00\x00")
    orig = _patch_mqtt_socket(sock)
    try:
        c = MQTTClient(b"cid", "127.0.0.1")
        assert c.connect() == 0
        out = sock._write_buffer.getvalue()
        assert out == b"\x10\x0f\x00\x04MQTT\x04\x02\x00\x00\x00\x03cid", out
    finally:
        _restore_mqtt_socket(orig)


def test_connect_utf8():
    fields = ("cl\u00ef", "us\u00e9", "\u00b0F", "t/\u00e9", "\u00b0F")
    for values in (fields, tuple(s.encode() for s in fields)):
        sock = Socket(b"\x20\x02\x00\x00")
        orig = _patch_mqtt_socket(sock)
        try:
            c = MQTTClient(values[0], "127.0.0.1", user=values[1], password=values[2])
            c.set_last_will(values[3], values[4], retain=True, qos=1)
            assert c.connect() == 0
            out = sock._write_buffer.getvalue()
            expected = (
                b"\x10\x26\x00\x04MQTT\x04\xee\x00\x00"
                b"\x00\x04cl\xc3\xaf\x00\x04t/\xc3\xa9\x00\x03\xc2\xb0F"
                b"\x00\x04us\xc3\xa9\x00\x03\xc2\xb0F"
            )
            assert out == expected, out
        finally:
            _restore_mqtt_socket(orig)


def test_connect_short_connack_raises():
    sock = Socket(b"")
    orig = _patch_mqtt_socket(sock)
    try:
        c = MQTTClient(b"cid", "127.0.0.1")
        try:
            c.connect()
            assert False, "expected MQTTException"
        except MQTTException as e:
            assert e.args == (-1,)
    finally:
        _restore_mqtt_socket(orig)


def test_connect_none_connack_raises():
    sock = Socket()
    sock.read = lambda n: None
    orig = _patch_mqtt_socket(sock)
    try:
        c = MQTTClient(b"cid", "127.0.0.1")
        try:
            c.connect()
            assert False, "expected MQTTException"
        except MQTTException as e:
            assert e.args == (-1,)
    finally:
        _restore_mqtt_socket(orig)


test_subscribe_short_topic()
test_subscribe_long_topic()
test_unsubscribe_long_topic()
test_publish_utf8()
test_publish_bytes()
test_subunsub_utf8()
test_connect_ok()
test_connect_utf8()
test_connect_short_connack_raises()
test_connect_none_connack_raises()
