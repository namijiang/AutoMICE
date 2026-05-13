from setuptools import find_packages, setup


with open("README.md", "r", encoding="utf-8") as f:
    LONG_DESCRIPTION = f.read()


setup(
    name="automice",
    version="1.0.0",
    description="AutoMICE: Automated Micro-CT Imaging Contouring Engine for mouse micro-CT segmentation.",
    long_description=LONG_DESCRIPTION,
    long_description_content_type="text/markdown",
    author="Lu Jiang",
    url="https://github.com/namijiang/AutoMICE",
    license="Apache-2.0",
    packages=find_packages(exclude=("tests", "huggingface_demo")),
    python_requires=">=3.9",
    install_requires=[
        "monai==1.2.0",
        "nibabel>=5.0.0",
        "numpy>=1.22,<2.0",
        "scipy>=1.10",
        "einops>=0.6.0",
        "tqdm>=4.65.0",
    ],
    extras_require={
        "dicom": ["itk>=5.3.0"],
        "demo": ["gradio>=4.0.0", "matplotlib>=3.7.0", "Pillow>=10.0.0"],
    },
    entry_points={
        "console_scripts": [
            "automice=automice.inference:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: Apache Software License",
        "Operating System :: OS Independent",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
    ],
)
