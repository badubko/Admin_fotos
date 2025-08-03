document.addEventListener('DOMContentLoaded', () => {
    const config = {}; // Stores the current configuration values
    let originalConfig = {}; // Stores the configuration as read from the file
    let unsavedChanges = false;

    const mainSaveBtn = document.getElementById('save-main-btn');
    const errorMessageDiv = document.getElementById('error-message');

    // --- Helper Functions ---

    function showErrorMessage(message) {
        errorMessageDiv.textContent = message;
        errorMessageDiv.style.display = 'block';
    }

    function hideErrorMessage() {
        errorMessageDiv.style.display = 'none';
    }

    function setSaveButtonState(isChanged) {
        unsavedChanges = isChanged;
        if (isChanged) {
            mainSaveBtn.classList.remove('green');
            mainSaveBtn.classList.add('red');
        } else {
            mainSaveBtn.classList.remove('red');
            mainSaveBtn.classList.add('green');
        }
    }

    // Compares current config with original to detect changes
    function checkForChanges() {
        const currentConfigString = JSON.stringify(config);
        const originalConfigString = JSON.stringify(originalConfig);
        setSaveButtonState(currentConfigString !== originalConfigString);
    }

    function renderMainPanel() {
        // Render radio buttons
        document.getElementById(`get_ctime_${config.get_ctime_from_dir}`).checked = true;
        document.getElementById(`ignore_resized_${config.ignore_resized}`).checked = true;

        // Render paths
        document.getElementById('sd_full_dir_value').textContent = config.sd_full_dir;
        document.getElementById('temp_struct_path_value').textContent = config.temp_struct_path;
        document.getElementById('files_to_ignore_path_value').textContent = config.files_to_ignore_path;

        // Render repos list
        const reposList = document.getElementById('repos_to_search_paths_list');
        reposList.innerHTML = '';
        config.repos_to_search_paths.forEach(repo => {
            const li = document.createElement('li');
            li.textContent = repo;
            reposList.appendChild(li);
        });

        checkForChanges();
    }

    // --- Backend API Simulation (PLACEHOLDER FUNCTIONS) ---
    // These functions would make actual HTTP requests to your Python backend.
    // For demonstration, they return hardcoded data or simulate success/failure.

    async function fetchConfigFromFile() {
        // In a real application, this would be an AJAX call to your backend:
        // try {
        //     const response = await fetch('/api/get_config');
        //     if (!response.ok) throw new Error('Failed to fetch config file.');
        //     return await response.json();
        // } catch (error) {
        //     console.error("Error fetching config:", error);
        //     throw new Error("Could not read define_dirs.py. Please create it manually.");
        // }

        // --- SIMULATED DATA FOR DEMONSTRATION ---
        // This simulates the content of define_dirs.py
        return new Promise((resolve, reject) => {
            setTimeout(() => {
                const simulatedPythonConfig = {
                    get_ctime_from_dir: false,
                    ignore_resized: true,
                    sd_full_dir: '/XX/Copias_Fotos_SD_Cards_y_cels/Some_SD_dir',
                    temp_struct_path: '/XX/Temp_Structs/Some_temp_dir',
                    predefined_repo_base_dir: "/samba",
                    repos_to_search_paths: [
                        "/samba/public-q/Photos/Dir1",
                        "/samba/badubko-q/Photos/Dir0"
                    ],
                    files_to_ignore_path: "/samba/public-q/Photos/files_to_ignore.csv"
                };
                resolve(simulatedPythonConfig);
            }, 500); // Simulate network delay
        });
    }

    async function saveConfigToFile(newConfig) {
        // In a real application, this would be an AJAX call to your backend:
        // try {
        //     const response = await fetch('/api/save_config', {
        //         method: 'POST',
        //         headers: { 'Content-Type': 'application/json' },
        //         body: JSON.stringify(newConfig)
        //     });
        //     if (!response.ok) {
        //         const errorData = await response.json();
        //         throw new Error(errorData.message || 'Failed to save config.');
        //     }
        //     return true; // Indicate success
        // } catch (error) {
        //     console.error("Error saving config:", error);
        //     throw new Error(error.message || "Could not save define_dirs.py. Check backup directory.");
        // }

        // --- SIMULATED SUCCESS/FAILURE FOR DEMONSTRATION ---
        return new Promise((resolve, reject) => {
            setTimeout(() => {
                // Simulate a potential error, e.g., backup directory missing
                // if (Math.random() < 0.1) { // 10% chance of failure
                //     reject(new Error("Simulated: Backup directory './Libraries/backup/' does not exist. Please create it manually and retry."));
                // } else {
                    resolve(true);
                // }
            }, 700);
        });
    }

    async function listDirectories(path) {
        // In a real application, this would be an AJAX call to your backend:
        // try {
        //     const response = await fetch(`/api/list_dirs?path=${encodeURIComponent(path)}`);
        //     if (!response.ok) throw new Error('Failed to list directories.');
        //     return await response.json(); // Returns { currentPath: '/current/path', directories: ['dir1', 'dir2'] }
        // } catch (error) {
        //     console.error("Error listing directories:", error);
        //     return { currentPath: path, directories: [] }; // Return empty on error
        // }

        // --- SIMULATED DATA FOR DEMONSTRATION ---
        const simulatedDirs = {
            '/': { currentPath: '/', directories: ['XX', 'samba'] },
            '/XX': { currentPath: '/XX', directories: ['Copias_Fotos_SD_Cards_y_cels', 'Temp_Structs'] },
            '/XX/Copias_Fotos_SD_Cards_y_cels': { currentPath: '/XX/Copias_Fotos_SD_Cards_y_cels', directories: ['Some_SD_dir', 'Some_SD_dir1', 'Some_SD_dir2'] },
            '/XX/Temp_Structs': { currentPath: '/XX/Temp_Structs', directories: ['Some_temp_dir', 'Some_temp_dir0', 'Some_temp_dir1'] },
            '/samba': { currentPath: '/samba', directories: ['public-q', 'badubko-q', 'shared'] },
            '/samba/public-q': { currentPath: '/samba/public-q', directories: ['Photos', 'Documents'] },
            '/samba/badubko-q': { currentPath: '/samba/badubko-q', directories: ['Photos', 'Projects'] },
            '/samba/public-q/Photos': { currentPath: '/samba/public-q/Photos', directories: ['Dir1', 'Dir3'] },
            '/samba/badubko-q/Photos': { currentPath: '/samba/badubko-q/Photos', directories: ['Dir0', 'Dir2'] },
        };

        return new Promise(resolve => {
            setTimeout(() => {
                const data = simulatedDirs[path] || { currentPath: path, directories: [] };
                resolve(data);
            }, 300);
        });
    }

    async function createDirectory(path) {
        // In a real application, this would be an AJAX call to your backend:
        // try {
        //     const response = await fetch('/api/create_dir', {
        //         method: 'POST',
        //         headers: { 'Content-Type': 'application/json' },
        //         body: JSON.stringify({ path })
        //     });
        //     if (!response.ok) {
        //         const errorData = await response.json();
        //         throw new Error(errorData.message || 'Failed to create directory.');
        //     }
        //     return true;
        // } catch (error) {
        //     console.error("Error creating directory:", error);
        //     throw new Error(error.message || "Could not create directory.");
        // }

        // --- SIMULATED SUCCESS/FAILURE FOR DEMONSTRATION ---
        return new Promise((resolve, reject) => {
            setTimeout(() => {
                if (path.includes('error')) { // Simulate error for paths containing 'error'
                    reject(new Error(`Simulated: Cannot create directory at ${path}. Permission denied.`));
                } else {
                    console.log(`Simulated: Directory created: ${path}`);
                    resolve(true);
                }
            }, 500);
        });
    }

    // --- Modal Handling ---
    const modals = document.querySelectorAll('.modal');
    let currentOpenModal = null;
    let tempSelectedPath = ''; // Stores path selected in modals before saving

    function openModal(modalId, initialPath = '') {
        hideErrorMessage(); // Clear any main panel errors
        currentOpenModal = document.getElementById(modalId);
        currentOpenModal.style.display = 'flex'; // Use flex to center
        tempSelectedPath = initialPath; // Reset temp selection

        if (modalId === 'sd_full_dir_panel') {
            loadDirectoryContent(initialPath, document.getElementById('sd_full_dir_list'), 'radio', config.sd_full_dir);
        } else if (modalId === 'temp_struct_path_panel') {
            loadDirectoryContent(initialPath, document.getElementById('temp_struct_path_list'), 'radio', config.temp_struct_path);
        } else if (modalId === 'repos_to_search_paths_panel') {
            renderReposEditList();
        } else if (modalId === 'add_new_repo_panel') {
            loadDirectoryContent(config.predefined_repo_base_dir, document.getElementById('add_repo_dir_list'), 'add');
        } else if (modalId === 'new_temp_dir_panel') {
            const parentPath = initialPath.substring(0, initialPath.lastIndexOf('/')) || '/';
            document.getElementById('new_temp_dir_path').value = parentPath + '/';
        }
    }

    function closeModal(modal) {
        modal.style.display = 'none';
        currentOpenModal = null;
    }

    // --- Directory Listing Logic for Modals ---
    async function loadDirectoryContent(path, listElement, selectionType, currentSelectedValue = '') {
        listElement.innerHTML = ''; // Clear previous list
        hideErrorMessage(); // Clear modal-specific errors

        try {
            const data = await listDirectories(path);
            const directories = data.directories;
            const currentPath = data.currentPath;

            // Update tempSelectedPath for current modal navigation
            tempSelectedPath = currentPath;

            if (currentPath !== '/') { // Don't show ".." for root
                const parentDirItem = document.createElement('div');
                parentDirItem.classList.add('dir-item', 'parent-dir');
                parentDirItem.textContent = '..';
                parentDirItem.addEventListener('click', () => {
                    const parentPath = currentPath.substring(0, currentPath.lastIndexOf('/')) || '/';
                    loadDirectoryContent(parentPath, listElement, selectionType, currentSelectedValue);
                });
                listElement.appendChild(parentDirItem);
            }

            if (directories.length === 0) {
                const noDirs = document.createElement('div');
                noDirs.classList.add('dir-item');
                noDirs.textContent = '(No subdirectories)';
                listElement.appendChild(noDirs);
            } else {
                directories.forEach(dir => {
                    const dirItem = document.createElement('div');
                    dirItem.classList.add('dir-item');

                    const fullDirPath = `${currentPath === '/' ? '' : currentPath}/${dir}`;

                    if (selectionType === 'radio') {
                        const radio = document.createElement('input');
                        radio.type = 'radio';
                        radio.name = 'selected_dir';
                        radio.value = fullDirPath;
                        radio.checked = (fullDirPath === currentSelectedValue);
                        radio.addEventListener('change', () => {
                            tempSelectedPath = fullDirPath; // Update temp selection on radio change
                        });
                        dirItem.appendChild(radio);
                    }

                    const span = document.createElement('span');
                    span.textContent = dir;
                    span.addEventListener('click', () => {
                        loadDirectoryContent(fullDirPath, listElement, selectionType, currentSelectedValue);
                    });
                    dirItem.appendChild(span);

                    if (selectionType === 'add') {
                        const addBtn = document.createElement('button');
                        addBtn.classList.add('add-btn');
                        addBtn.textContent = 'ADD';
                        addBtn.addEventListener('click', (e) => {
                            e.stopPropagation(); // Prevent parent click event
                            addRepoToList(fullDirPath);
                        });
                        dirItem.appendChild(addBtn);
                    }

                    listElement.appendChild(dirItem);
                });
            }
            // If it's a radio selection, ensure the currently selected one is still marked if navigating
            if (selectionType === 'radio' && currentSelectedValue) {
                const currentRadio = listElement.querySelector(`input[value="${currentSelectedValue}"]`);
                if (currentRadio) {
                    currentRadio.checked = true;
                    // If the currentSelectedValue is not in the current view, tempSelectedPath should remain the actual currentSelectedValue
                    tempSelectedPath = currentSelectedValue;
                } else {
                    // If the currentSelectedValue is not in the current view, it means we navigated away from its parent.
                    // The radio buttons in the current view represent potential new selections.
                    // The tempSelectedPath should reflect the *current* path being viewed, not the previously selected one.
                    // This ensures that if the user navigates back to the original path, the radio is still selected.
                    // For now, we'll keep tempSelectedPath as the current directory being displayed.
                }
            } else if (selectionType === 'radio') {
                 // If no currentSelectedValue (e.g., initial load or parent dir),
                 // and a radio button is clicked, tempSelectedPath will be updated by its event listener.
                 // If no radio is selected, tempSelectedPath should reflect the current browsing path.
                 // This is handled by `tempSelectedPath = currentPath;` above.
            }

        } catch (error) {
            showErrorMessage(error.message);
        }
    }


    // --- Repositories Edit List Logic ---
    function renderReposEditList() {
        const reposEditList = document.getElementById('repos_edit_list');
        reposEditList.innerHTML = '';
        config.repos_to_search_paths.forEach(repo => {
            const li = document.createElement('li');
            li.textContent = repo;
            const deleteBtn = document.createElement('button');
            deleteBtn.classList.add('delete-btn');
            deleteBtn.textContent = 'DELETE';
            deleteBtn.addEventListener('click', () => deleteRepoFromList(repo));
            li.appendChild(deleteBtn);
            reposEditList.appendChild(li);
        });
    }

    function deleteRepoFromList(repoToDelete) {
        config.repos_to_search_paths = config.repos_to_search_paths.filter(repo => repo !== repoToDelete);
        renderReposEditList(); // Re-render the list immediately
        setSaveButtonState(true); // Mark main save button as red
    }

    function addRepoToList(newRepo) {
        if (!config.repos_to_search_paths.includes(newRepo)) {
            config.repos_to_search_paths.push(newRepo);
            setSaveButtonState(true); // Mark main save button as red
            closeModal(document.getElementById('add_new_repo_panel'));
            renderReposEditList(); // Refresh the list in the parent modal
            openModal('repos_to_search_paths_panel'); // Re-open the parent modal
        } else {
            showErrorMessage('Repository already exists in the list.');
        }
    }


    // --- Event Listeners ---

    // Initial load of configuration
    async function initializeConfigurator() {
        try {
            const fetchedConfig = await fetchConfigFromFile();
            Object.assign(config, fetchedConfig); // Deep copy for config
            Object.assign(originalConfig, JSON.parse(JSON.stringify(fetchedConfig))); // Deep copy for originalConfig
            renderMainPanel();
            hideErrorMessage();
        } catch (error) {
            showErrorMessage(error.message);
            // Disable interactions if config cannot be loaded
            document.querySelectorAll('.edit-btn, .radio-group input, #save-main-btn').forEach(el => el.disabled = true);
        }
    }

    // Radio button changes
    document.querySelectorAll('input[name="get_ctime_from_dir"]').forEach(radio => {
        radio.addEventListener('change', (e) => {
            config.get_ctime_from_dir = (e.target.value === 'True');
            checkForChanges();
        });
    });

    document.querySelectorAll('input[name="ignore_resized"]').forEach(radio => {
        radio.addEventListener('change', (e) => {
            config.ignore_resized = (e.target.value === 'True');
            checkForChanges();
        });
    });

    // Main SAVE button
    mainSaveBtn.addEventListener('click', async () => {
        if (!unsavedChanges) {
            showErrorMessage("No changes to save.");
            return;
        }
        mainSaveBtn.disabled = true; // Prevent double clicks
        hideErrorMessage();
        try {
            await saveConfigToFile(config);
            // If save is successful, update originalConfig and reset button
            Object.assign(originalConfig, JSON.parse(JSON.stringify(config)));
            setSaveButtonState(false);
            showErrorMessage("Configuration saved successfully!");
        } catch (error) {
            showErrorMessage(error.message);
        } finally {
            mainSaveBtn.disabled = false;
        }
    });

    // EDIT buttons for paths
    document.querySelectorAll('.edit-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const panelId = e.target.dataset.panel;
            let initialPath = '';
            if (panelId === 'sd_full_dir_panel') {
                initialPath = config.sd_full_dir;
            } else if (panelId === 'temp_struct_path_panel') {
                initialPath = config.temp_struct_path;
            }
            openModal(panelId, initialPath);
        });
    });

    // Modal BACK buttons
    document.querySelectorAll('.modal .back-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const modal = e.target.closest('.modal');
            closeModal(modal);
            // If returning from 'New Temp Structure Dir' to 'Select Temp Structure Path'
            if (modal.id === 'new_temp_dir_panel') {
                openModal('temp_struct_path_panel', tempSelectedPath); // Re-open parent modal with its last path
            }
            hideErrorMessage(); // Clear any modal-specific errors
        });
    });

    // Modal SAVE buttons (for path selectors and repos)
    document.querySelectorAll('.modal .save-modal-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const targetConfigKey = e.target.dataset.target;
            const modal = e.target.closest('.modal');
            hideErrorMessage(); // Clear any modal errors

            if (targetConfigKey === 'sd_full_dir' || targetConfigKey === 'temp_struct_path') {
                // For path selection modals, tempSelectedPath holds the chosen value
                if (tempSelectedPath) {
                    config[targetConfigKey] = tempSelectedPath;
                    document.getElementById(`${targetConfigKey}_value`).textContent = tempSelectedPath;
                    checkForChanges();
                    closeModal(modal);
                } else {
                    showErrorMessage("Please select a directory or navigate to one.");
                }
            } else if (targetConfigKey === 'repos_to_search_paths') {
                // For repos, changes are already applied to config.repos_to_search_paths by deleteRepoFromList/addRepoToList
                checkForChanges();
                closeModal(modal);
            }
        });
    });

    // NEW DIR button in Temp Structure Path Panel
    document.querySelector('#temp_struct_path_panel .new-dir-btn').addEventListener('click', () => {
        closeModal(document.getElementById('temp_struct_path_panel'));
        // Pass the current path of the temp_struct_path_panel to the new dir panel
        openModal('new_temp_dir_panel', tempSelectedPath);
    });

    // CREATE button in New Temp Structure Dir Panel
    document.getElementById('create-new-dir-btn').addEventListener('click', async () => {
        const newDirPathInput = document.getElementById('new_temp_dir_path');
        const newDirPath = newDirPathInput.value.trim();
        if (!newDirPath) {
            showErrorMessage("Please enter a directory name.");
            return;
        }
        hideErrorMessage(); // Clear previous error

        try {
            await createDirectory(newDirPath);
            // Update config.temp_struct_path to the newly created directory
            config.temp_struct_path = newDirPath;
            document.getElementById('temp_struct_path_value').textContent = newDirPath;
            checkForChanges(); // Mark main save button red
            closeModal(document.getElementById('new_temp_dir_panel'));
            openModal('temp_struct_path_panel', newDirPath); // Re-open parent with new dir selected
        } catch (error) {
            showErrorMessage(error.message);
        }
    });

    // ADD a NEW Repo button
    document.querySelector('#repos_to_search_paths_panel .add-new-repo-btn').addEventListener('click', () => {
        closeModal(document.getElementById('repos_to_search_paths_panel'));
        openModal('add_new_repo_panel');
    });


    // Initialize the application
    initializeConfigurator();
});
