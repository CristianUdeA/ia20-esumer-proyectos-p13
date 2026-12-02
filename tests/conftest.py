"""Aislamiento global: las pruebas no deben contactar servicios externos."""

import socket

import pytest


_socket_connect = socket.socket.connect


def _forbid_external_client(*args, **kwargs):
    raise AssertionError("A local test attempted to create an external client")


def _forbid_non_local_socket_connect(sock, address):
    host = address[0] if isinstance(address, tuple) else address
    if host in {"127.0.0.1", "::1", "localhost"}:
        return _socket_connect(sock, address)
    raise AssertionError("A local test attempted an external network connection")


@pytest.fixture(autouse=True)
def forbid_external_network(monkeypatch):
    """Permite solo destinos locales durante la suite."""
    monkeypatch.setattr(socket, "create_connection", _forbid_external_client)
    monkeypatch.setattr(socket.socket, "connect", _forbid_non_local_socket_connect)
