# SRTK Trading: an honest strategy tester

A Python research project that turns trading ideas into exact rules and checks whether they really work on years of historical prices. It only reads data and **never places orders**.

**The short answer: in the final rerun with realistic costs, none of the tested strategies passed.** The value of the project is the method that shows this instead of hiding it.

## How a test works

1. **Rules first.** The rules and the pass condition are written down before the test runs (`analiz/*_kurallari.md`).
2. **Separate exam data.** Ideas are developed on one part of the data and judged once on data that was not used.
3. **Realistic costs.** Spread and overnight fees are measured, commission is an estimate. Early assumptions turned out to be wrong, so the tests were repeated ([`gercek_maliyet.md`](analiz/gercek_maliyet.md)).
4. **Comparison with chance.** Results are compared with random entries and shuffled signals.
5. **Positive control.** An artificial edge is added to the data to prove that the tester finds a profit when there is one.

## Structure

| Folder | Content |
|---|---|
| `srtk/` | Engine: builds larger candles from 1-minute data, detects market structure step by step without looking ahead, follows trades; also builds blind review pages |
| `analiz/` | One script per experiment, with its rules and results |
| `tests/` | 24 tests, 4 of them need the price data |

## Run it

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -t .
```

Price data is not included because of its size and license. With MetaTrader 5 installed on Windows, `python -m srtk.mt5_data EURUSD GBPUSD` downloads it into `data/`.

Notes and code comments are in Turkish. Developed with the help of an AI assistant (Claude).

*This is a research project, not financial advice.*
