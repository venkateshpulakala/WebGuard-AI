from packaging.version import Version, InvalidVersion


def compare_versions(version1, version2):

    try:
        v1 = Version(str(version1))
        v2 = Version(str(version2))

        if v1 < v2:
            return -1

        elif v1 > v2:
            return 1

        return 0

    except InvalidVersion:
        return None


def check_version_range(
    detected_version,
    vulnerable_data
):

    if not detected_version:
        return "Unknown - version not detected"

    criteria = vulnerable_data.get("criteria", "")

    affected_version = criteria.split(":")[5] if criteria else "*"

    start_including = vulnerable_data.get(
        "versionStartIncluding"
    )

    start_excluding = vulnerable_data.get(
        "versionStartExcluding"
    )

    end_including = vulnerable_data.get(
        "versionEndIncluding"
    )

    end_excluding = vulnerable_data.get(
        "versionEndExcluding"
    )

    # Exact version match
    if affected_version not in ("*", "-"):

        comparison = compare_versions(
            detected_version,
            affected_version
        )

        if comparison is None:
            return "Unknown - unsupported version format"

        if comparison != 0:
            return "Not affected"

    # Minimum inclusive version
    if start_including:

        comparison = compare_versions(
            detected_version,
            start_including
        )

        if comparison is None:
            return "Unknown - unsupported version format"

        if comparison < 0:
            return "Not affected"

    # Minimum exclusive version
    if start_excluding:

        comparison = compare_versions(
            detected_version,
            start_excluding
        )

        if comparison is None:
            return "Unknown - unsupported version format"

        if comparison <= 0:
            return "Not affected"

    # Maximum inclusive version
    if end_including:

        comparison = compare_versions(
            detected_version,
            end_including
        )

        if comparison is None:
            return "Unknown - unsupported version format"

        if comparison > 0:
            return "Not affected"

    # Maximum exclusive version
    if end_excluding:

        comparison = compare_versions(
            detected_version,
            end_excluding
        )

        if comparison is None:
            return "Unknown - unsupported version format"

        if comparison >= 0:
            return "Not affected"

    return "Potentially affected - further validation required"