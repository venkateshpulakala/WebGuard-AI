from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from app.schemas.scan_schema import ScanRequest
from app.scanner.scanner_engine import run_scanner
from app.services.scan_service import scans

from sqlalchemy.orm import Session

from app.database.database import get_db, SessionLocal
from app.database.scan_model import ScanHistory

from datetime import datetime, timezone
import uuid


router = APIRouter()


# --------------------------------------------------
# 1. URL VALIDATION
# --------------------------------------------------

@router.post("/validate-url")
def validate_url(request: ScanRequest):

    return {
        "message": "URL is valid",
        "url": str(request.url)
    }


# --------------------------------------------------
# 2. START WEBSITE SCAN
# --------------------------------------------------

@router.post("/scan")
def start_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    scan_id = str(uuid.uuid4())

    new_scan = ScanHistory(
        scan_id=scan_id,
        url=str(request.url),
        status="running"
    )

    db.add(new_scan)
    db.commit()

    scans[scan_id] = {
        "url": str(request.url),
        "status": "running",
        "report": None
    }

    background_tasks.add_task(
        perform_scan,
        str(request.url),
        scan_id
    )

    return {
        "scan_id": scan_id,
        "url": str(request.url),
        "status": "running"
    }


# --------------------------------------------------
# 3. GET SCAN STATUS
# --------------------------------------------------

@router.get("/scan/{scan_id}")
def get_scan_status(
    scan_id: str,
    db: Session = Depends(get_db)
):

    scan = db.query(ScanHistory).filter(
        ScanHistory.scan_id == scan_id
    ).first()

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    return {
        "scan_id": scan.scan_id,
        "status": scan.status
    }


# --------------------------------------------------
# 4. GET PAGINATED SCAN HISTORY
# --------------------------------------------------

@router.get("/history")
def get_scan_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):

    history = db.query(
        ScanHistory.scan_id,
        ScanHistory.url,
        ScanHistory.status,
        ScanHistory.created_at,
        ScanHistory.completed_at
    ).order_by(
        ScanHistory.created_at.desc()
    ).offset(skip).limit(limit).all()

    return [
        {
            "scan_id": scan.scan_id,
            "url": scan.url,
            "status": scan.status,
            "created_at": scan.created_at,
            "completed_at": scan.completed_at
        }
        for scan in history
    ]



# --------------------------------------------------
# 5. GET SCAN STATISTICS
# --------------------------------------------------

@router.get("/statistics")
def get_scan_statistics(
    db: Session = Depends(get_db)
):

    total_scans = db.query(ScanHistory).count()

    completed_scans = db.query(ScanHistory).filter(
        ScanHistory.status == "completed"
    ).count()

    failed_scans = db.query(ScanHistory).filter(
        ScanHistory.status == "failed"
    ).count()

    running_scans = db.query(ScanHistory).filter(
        ScanHistory.status == "running"
    ).count()

    return {
        "total_scans": total_scans,
        "completed_scans": completed_scans,
        "failed_scans": failed_scans,
        "running_scans": running_scans
    }


# --------------------------------------------------
# GET VULNERABILITY STATISTICS
# --------------------------------------------------

@router.get("/vulnerability-statistics")
def get_vulnerability_statistics(
    db: Session = Depends(get_db)
):

    scans = db.query(ScanHistory.report).filter(
        ScanHistory.status == "completed"
    ).all()

    severity_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "info": 0
    }

    vulnerability_types = {}
    total_vulnerabilities = 0

    for scan in scans:

        report = scan.report

        if not isinstance(report, dict):
            continue

        vulnerabilities = report.get("vulnerabilities", [])

        if not isinstance(vulnerabilities, list):
            continue

        for vulnerability in vulnerabilities:

            if not isinstance(vulnerability, dict):
                continue

            severity = str(
                vulnerability.get("severity", "info")
            ).lower()

            if severity in severity_counts:
                severity_counts[severity] += 1
            else:
                severity_counts["info"] += 1

            vulnerability_type = (
                vulnerability.get("type")
                or vulnerability.get("category")
                or vulnerability.get("name")
                or "Other"
            )

            vulnerability_types[vulnerability_type] = (
                vulnerability_types.get(vulnerability_type, 0) + 1
            )

            total_vulnerabilities += 1

    return {
        "total_vulnerabilities": total_vulnerabilities,
        "severity_counts": severity_counts,
        "vulnerability_types": vulnerability_types
    }


# --------------------------------------------------
# 5. PERFORM SCAN IN BACKGROUND
# --------------------------------------------------

def perform_scan(url: str, scan_id: str):

    db = SessionLocal()

    try:

        report = run_scanner(url)

        scan = db.query(ScanHistory).filter(
            ScanHistory.scan_id == scan_id
        ).first()

        if not scan:
            raise Exception("Scan record not found")

        scan.status = "completed"
        scan.completed_at = datetime.now(timezone.utc)
        scan.report = report

        db.commit()

        scans[scan_id]["report"] = report
        scans[scan_id]["status"] = "completed"

    except Exception as error:

        db.rollback()

        scan = db.query(ScanHistory).filter(
            ScanHistory.scan_id == scan_id
        ).first()

        if scan:
            scan.status = "failed"
            scan.error = str(error)
            db.commit()

        if scan_id in scans:
            scans[scan_id]["status"] = "failed"
            scans[scan_id]["error"] = str(error)

    finally:

        db.close()


# --------------------------------------------------
# 6. GET SCAN RESULTS
# --------------------------------------------------

@router.get("/results/{scan_id}")
def get_scan_results(
    scan_id: str,
    db: Session = Depends(get_db)
):

    scan = db.query(ScanHistory).filter(
        ScanHistory.scan_id == scan_id
    ).first()

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    if scan.status != "completed":

        return {
            "scan_id": scan_id,
            "status": scan.status,
            "message": "Scan results are not ready yet"
        }

    return {
        "scan_id": scan.scan_id,
        "status": scan.status,
        "results": scan.report
    }


# --------------------------------------------------
# 7. GET COMPLETE SCAN REPORT
# --------------------------------------------------

@router.get("/report/{scan_id}")
def get_scan_report(
    scan_id: str,
    db: Session = Depends(get_db)
):

    scan = db.query(ScanHistory).filter(
        ScanHistory.scan_id == scan_id
    ).first()

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    if scan.status != "completed":

        return {
            "scan_id": scan.scan_id,
            "status": scan.status,
            "message": "Report is not ready yet"
        }

    return {
        "scan_id": scan.scan_id,
        "url": scan.url,
        "status": scan.status,
        "created_at": scan.created_at,
        "completed_at": scan.completed_at,
        "report": scan.report
    }



@router.get("/vulnerabilities")
def get_all_vulnerabilities(db: Session = Depends(get_db)):

    scans = db.query(
        ScanHistory.url,
        ScanHistory.report,
        ScanHistory.completed_at
    ).filter(
        ScanHistory.status == "completed"
    ).all()

    all_vulnerabilities = []

    for scan in scans:

        report = scan.report

        if not isinstance(report, dict):
            continue

        vulnerabilities = report.get("vulnerabilities", [])

        if not isinstance(vulnerabilities, list):
            continue

        for vulnerability in vulnerabilities:

            if not isinstance(vulnerability, dict):
                continue

            all_vulnerabilities.append({
                "website": scan.url,
                "finding": vulnerability.get("name")
                    or vulnerability.get("type")
                    or vulnerability.get("category")
                    or "Unknown Finding",
                "severity": vulnerability.get("severity", "info"),
                "description": vulnerability.get("description", "No description available"),
                "scan_date": (
                    scan.completed_at.isoformat()
                    if scan.completed_at else None
                )
            })

    return {
        "total": len(all_vulnerabilities),
        "vulnerabilities": all_vulnerabilities
    }