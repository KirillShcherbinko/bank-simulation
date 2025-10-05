import pytest
import simpy
import random
from bank_simulation import (
    set_time, service_process, customer, setup, run_simulation
)


def test_set_time_format(monkeypatch):
    """Проверяет формат возвращаемого времени."""
    monkeypatch.setattr("time.time", lambda: 0)
    t = set_time(0)
    assert isinstance(t, str)
    assert len(t.split(':')) == 2 or len(t.split(':')) == 3


@pytest.mark.parametrize("mean", [100, 200, 300])
def test_service_process(monkeypatch, mean):
    """Проверяет корректность выполнения процесса обслуживания."""
    env = simpy.Environment()
    queue = simpy.Resource(env, capacity=1)

    # фиксируем случайность
    monkeypatch.setattr(random, "expovariate", lambda rate: 5)

    proc = env.process(service_process(env, "Test", queue, mean, "test"))
    env.run()

    # Проверим, что симуляция действительно прошла 5 единиц времени
    assert env.now == 5


def test_customer_with_teller(monkeypatch):
    """Проверка сценария обслуживания у кассира."""
    env = simpy.Environment()
    teller_queue = simpy.Resource(env, capacity=1)
    atm_queue = simpy.Resource(env, capacity=1)

    # фиксируем случайность: сначала True (только кассир)
    monkeypatch.setattr(random, "choice", lambda seq: True)
    monkeypatch.setattr(random, "expovariate", lambda rate: 5)

    env.process(customer(env, "Customer 1", teller_queue, atm_queue))
    env.run()
    assert env.now == 5


def test_customer_with_atm_and_teller(monkeypatch):
    """Проверка сценария, где клиент сначала пользуется банкоматом, потом идёт к кассиру."""
    env = simpy.Environment()
    teller_queue = simpy.Resource(env, capacity=1)
    atm_queue = simpy.Resource(env, capacity=1)

    # последовательность вызовов random.choice
    # 1) False -> выбирает банкомат
    # 2) True -> после банкомата идёт к кассиру
    choices = iter([False, True])
    monkeypatch.setattr(random, "choice", lambda seq: next(choices))
    monkeypatch.setattr(random, "expovariate", lambda rate: 5)

    env.process(customer(env, "Customer 2", teller_queue, atm_queue))
    env.run()

    # клиент прошёл 2 этапа: банкомат + кассир
    assert env.now == 10


def test_setup_creates_customers(monkeypatch):
    """Проверка, что setup создаёт клиентов."""
    env = simpy.Environment()
    monkeypatch.setattr(random, "expovariate", lambda rate: 1)
    gen = setup(env, 1, 1, 1 / 10)

    # Проверим, что это генератор
    assert hasattr(gen, "__iter__")


def test_run_simulation(monkeypatch):
    """Проверка запуска симуляции."""
    monkeypatch.setattr(random, "expovariate", lambda rate: 1)
    monkeypatch.setattr(random, "choice", lambda seq: True)
    result = run_simulation(simulation_t=10, num_tellers=1, num_atms=1, arrival_rate=1)
    assert result == 10
