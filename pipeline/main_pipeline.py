from logger import get_logger

logger = get_logger("MAIN_PIPELINE")

def run_pipeline():
    logger.info("Pipeline started.")
    print("Pipeline running... (skeleton)")
    logger.info("Pipeline finished.")

if __name__ == "__main__":
    run_pipeline()
