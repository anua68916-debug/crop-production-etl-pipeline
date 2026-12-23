from extract import extract
from transform import transform
from load import load, record_failed_run, record_successful_run
from analyse import analyse


def main():
    try:
        raw = extract()
        quality_report = {}
        clean = transform(raw, quality_report)
        load(clean)
        analyse()
        record_successful_run(len(clean), quality_report)
    except Exception as error:
        record_failed_run(error)
        raise


if __name__ == "__main__":
    main()