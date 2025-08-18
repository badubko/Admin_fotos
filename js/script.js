document.addEventListener('DOMContentLoaded', () => {
    const config = {};
    let originalConfig = {};
    let unsavedChanges = false;
    let currentPathForModal = ''; // Stores the current path being displayed in the directory browser modals

    const mainSaveBtn = document.getElementById('save-main-btn');
    const errorMessageDiv = document.getElementById('error-message'); // Main panel error message

    // --- Helper Functions ---
    function showErrorMessage(message, modalId = null) {
        if (modalId) {
            const modalErrorDiv = document.getElementById(`modal-error-${modalId}`);
            if (modalErrorDiv) {
                modalErrorDiv.textContent = message;
                modalErrorDiv.style.display = 'block';
            }
        } else {
            errorMessageDiv.textContent = message;
            errorMessageDiv.style.display = 'block';
        }
    }

    function hideErrorMessage(modalId = null) {
        if (modalId) {
            const modalErrorDiv = document.getElementById(`modal-error-${modalId}`);
            if (modalErrorDiv) {
                modalErrorDiv.style.display = 'none';
            }
        } else {
            errorMessageDiv.style.display = 'none';
        }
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

    function checkForChanges() {
        // Create deep copies to ensure accurate comparison, especially for arrays
        const currentConfigCopy = JSON.parse(JSON.stringify(config));
        const originalConfigCopy = JSON.parse(JSON.stringify(originalConfig));

        // Sort arrays for consistent comparison, as order might change due to UI interactions
        if (currentConfigCopy.repos_to_search_paths) {
            currentConfigCopy.repos_to_search_paths.sort();
        }
        if (originalConfigCopy.repos_to_search_paths) {
            originalConfigCopy.repos_to_search_paths.sort();
        }

        setSaveButtonState(JSON.stringify(currentConfigCopy) !== JSON.stringify(originalConfigCopy));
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
        if (config.repos_to_search_paths && config.repos_to_search_paths.length > 0) {
            config.repos_to_search_paths.forEach(repo => {
                const li = document.createElement('li');
                li.textContent = repo;
                reposList.appendChild(li);
            });
        } else {
             const li = document.createElement('li');
             li.textContent = '(No repositories added)';
             li.style.fontStyle = 'italic';
             li.style.color = '#777';
             reposList.appendChild(li);
        }
        
        checkForChanges();
    }

    // --- Backend API Functions ---
    async function fetchConfigFromFile() {
        try {
            const response = await fetch('/api/get_config');
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to fetch config.');
            }
            return await response.json();
        }
        // Exponential backoff for retries
        catch (error) {
            console.error("Error fetching config:", error);
            throw new Error("Could not read or create define_dirs.py. Please check the 'Libraries' directory and server logs.");
        }
    }

    async function saveConfigToFile(newConfig) {
        try {
            const response = await fetch('/api/save_config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(newConfig)
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to save config.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error saving config:", error);
            throw new Error(error.message || "Could not save define_dirs.py. Check permissions.");
        }
    }

    async function listDirectories(path, modalId) {
        // Clear previous error message for this modal
        hideErrorMessage(modalId);
        try {
            const response = await fetch(`/api/list_dirs?path=${encodeURIComponent(path)}`);
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to list directories.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error listing directories:", error);
            showErrorMessage(error.message, modalId); // Show error specific to the modal
            return { currentPath: path, directories: [] };
        }
    }

    async function createDirectory(path, modalId) {
        hideErrorMessage(modalId); // Clear previous error message for this modal
        try {
            const response = await fetch('/api/create_dir', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ path: path })
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to create directory.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error creating directory:", error);
            showErrorMessage(error.message, modalId); // Show error specific to the modal
            throw new Error(error.message || "Could not create directory.");
        }
    }

    // --- Modal Handling ---
    const modals = document.querySelectorAll('.modal');
    function openModal(modalId) {
        hideErrorMessage(); // Clear any main panel errors
        // Hide all other modals first
        modals.forEach(modal => {
            modal.style.display = 'none';
            // Reset position when opening, just in case
            if (modal.classList.contains('movable')) {
                modal.querySelector('.modal-content').style.left = '';
                modal.querySelector('.modal-content').style.top = '';
                modal.querySelector('.modal-content').style.transform = '';
            }
        });
        document.getElementById(modalId).style.display = 'flex'; // Use flex to center
    }

    function closeModal(modalId) {
        document.getElementById(modalId).style.display = 'none';
        hideErrorMessage(modalId); // Clear any modal-specific errors
    }

    // --- Directory Listing Logic for Modals ---
    async function loadDirectoryContent(path, listElement, selectionType, currentSelectedValue = '', predefinedBaseDir = '', modalId) {
        listElement.innerHTML = '<div style="text-align: center; padding: 20px;">Loading directories...</div>'; // Show loading message
        hideErrorMessage(modalId); // Clear modal-specific errors before fetching

        try {
            const data = await listDirectories(path, modalId); // Pass modalId to listDirectories for error handling
            const directories = data.directories;
            const currentPath = data.currentPath;

            listElement.innerHTML = ''; // Clear loading message

            // Always set currentPathForModal to the path currently being displayed
            currentPathForModal = currentPath;

            // Add ".." parent directory item if not at root and not at the predefined base directory (for 'add' type)
            // For SD/Temp panels, ".." is always shown if not at '/'
            const displayParentDir = (currentPath !== '/') &&
                                     (selectionType === 'radio' || (selectionType === 'add' && currentPath !== predefinedBaseDir));

            if (displayParentDir) {
                const parentDirItem = document.createElement('div');
                parentDirItem.classList.add('dir-item', 'parent-dir');
                parentDirItem.textContent = '..';
                parentDirItem.addEventListener('click', () => {
                    const parentPath = os.path.dirname(currentPath); // Use os.path.dirname for robust parent path
                    loadDirectoryContent(parentPath, listElement, selectionType, currentSelectedValue, predefinedBaseDir, modalId);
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
                    const fullDirPath = os.path.join(currentPath, dir);

                    // Create the span for the directory name, always clickable for navigation
                    const span = document.createElement('span');
                    span.textContent = dir;
                    span.addEventListener('click', () => {
                        loadDirectoryContent(fullDirPath, listElement, selectionType, currentSelectedValue, predefinedBaseDir, modalId);
                    });
                    dirItem.appendChild(span);

                    if (selectionType === 'radio') {
                        // For radio selection, add radio button and handle its change
                        const radio = document.createElement('input');
                        radio.type = 'radio';
                        radio.name = 'selected_dir'; // All radios in this modal share the same name
                        radio.value = fullDirPath;
                        radio.checked = (fullDirPath === currentSelectedValue); // Pre-select if matches
                        radio.addEventListener('change', () => {
                            // When a radio is changed, update the 'currentSelectedValue' to reflect the active selection
                            // This ensures the SAVE button uses the truly selected path
                            const modal = listElement.closest('.modal');
                            if (modal) {
                                modal.dataset.selectedPath = fullDirPath; // Store the selected path on the modal element
                            }
                        });
                        dirItem.prepend(radio); // Add radio button before the span
                    } else if (selectionType === 'add') {
                        // For 'add' type (repos), add an 'ADD' button for each directory
                        const addBtn = document.createElement('button');
                        addBtn.classList.add('add-btn');
                        addBtn.textContent = 'ADD';
                        addBtn.addEventListener('click', (e) => {
                            e.stopPropagation(); // Prevent parent click from navigating
                            addRepoToList(fullDirPath, modalId);
                        });
                        dirItem.appendChild(addBtn);
                    }
                    listElement.appendChild(dirItem);
                });
            }

            // After rendering, for radio selection, make sure the SAVE button points to the correct value
            // Initialize data-selectedPath on modal with current config value for radio types
            const modal = listElement.closest('.modal');
            if (modal && selectionType === 'radio') {
                modal.dataset.selectedPath = currentSelectedValue; // Store the currently configured value
            }

        } catch (error) {
            // Error message already handled by listDirectories, just ensure noDirs is not overwritten
            if (listElement.innerHTML === '<div style="text-align: center; padding: 20px;">Loading directories...</div>') {
                 listElement.innerHTML = ''; // Clear loading if error came immediately
            }
            // Error message is shown by listDirectories itself
        }
    }


    // --- Repositories Edit List Logic ---
    function renderReposEditList() {
        const reposEditList = document.getElementById('repos_edit_list');
        reposEditList.innerHTML = '';
        if (config.repos_to_search_paths && config.repos_to_search_paths.length > 0) {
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
        } else {
             const li = document.createElement('li');
             li.textContent = '(No repositories in list)';
             li.style.fontStyle = 'italic';
             li.style.color = '#777';
             reposEditList.appendChild(li);
        }
    }

    function deleteRepoFromList(repoToDelete) {
        config.repos_to_search_paths = config.repos_to_search_paths.filter(repo => repo !== repoToDelete);
        renderReposEditList();
        setSaveButtonState(true);
    }

    function addRepoToList(newRepo, modalId) {
        hideErrorMessage(modalId); // Clear any error message in the 'Add New Repo' modal

        // --- New Validation Checks ---
        // 1. Check for duplication in repos_to_search_paths
        if (config.repos_to_search_paths.includes(newRepo)) {
            showErrorMessage('Repository already exists in the list.', modalId);
            return;
        }

        // Helper to check if a path is a subpath of another, or vice versa
        const isSubpathOrContains = (path1, path2) => {
            const normalizedPath1 = path1.endsWith(os.path.sep) ? path1 : path1 + os.path.sep;
            const normalizedPath2 = path2.endsWith(os.path.sep) ? path2 : path2 + os.path.sep;
            return normalizedPath1.startsWith(normalizedPath2) || normalizedPath2.startsWith(normalizedPath1);
        };

        // 2. Check if newRepo conflicts with sd_full_dir or temp_struct_path
        if (config.sd_full_dir && isSubpathOrContains(newRepo, config.sd_full_dir)) {
            showErrorMessage(`Cannot add: Repository conflicts with SD full directory: ${config.sd_full_dir}`, modalId);
            return;
        }
        if (config.temp_struct_path && isSubpathOrContains(newRepo, config.temp_struct_path)) {
            showErrorMessage(`Cannot add: Repository conflicts with Temp structure path: ${config.temp_struct_path}`, modalId);
            return;
        }

        // 3. Check if newRepo conflicts with any existing repos_to_search_paths
        for (const existingRepo of config.repos_to_search_paths) {
            if (isSubpathOrContains(newRepo, existingRepo)) {
                showErrorMessage(`Cannot add: Repository conflicts with existing repo: ${existingRepo}`, modalId);
                return;
            }
        }
        // --- End New Validation Checks ---

        config.repos_to_search_paths.push(newRepo);
        setSaveButtonState(true);
        closeModal('add_new_repo_panel');
        // Now open the parent modal and ensure its list is refreshed
        renderReposEditList(); // Refresh the list in the parent modal
        openModal('repos_to_search_paths_panel');
    }

    // --- Movable Modals Logic ---
    let isDragging = false;
    let currentModalContent = null;
    let initialX, initialY, xOffset, yOffset;

    // Attach mousedown listener to the draggable handle of each movable modal
    document.querySelectorAll('.modal.movable').forEach(modal => {
        const handle = modal.querySelector('.draggable-handle');
        const content = modal.querySelector('.modal-content');

        if (handle && content) {
            handle.addEventListener('mousedown', (e) => {
                isDragging = true;
                currentModalContent = content; // Store the actual content element being dragged
                initialX = e.clientX;
                initialY = e.clientY;

                // Get current position of the modal content
                // Need to use getBoundingClientRect or computedStyle for current position
                const rect = currentModalContent.getBoundingClientRect();
                xOffset = initialX - rect.left;
                yOffset = initialY - rect.top;

                // Set initial absolute position to prevent jump on first drag
                currentModalContent.style.position = 'absolute';
                currentModalContent.style.left = `${rect.left}px`;
                currentModalContent.style.top = `${rect.top}px`;
                currentModalContent.style.transform = 'none'; // Remove any existing transforms

                // Prevent text selection during drag
                e.stopPropagation();
            });
        }
    });

    // Global mousemove and mouseup listeners for dragging
    document.addEventListener('mousemove', (e) => {
        if (!isDragging || !currentModalContent) return;

        e.preventDefault(); // Prevent text selection and other default behaviors

        const newX = e.clientX - xOffset;
        const newY = e.clientY - yOffset;

        currentModalContent.style.left = `${newX}px`;
        currentModalContent.style.top = `${newY}px`;
    });

    document.addEventListener('mouseup', () => {
        isDragging = false;
        currentModalContent = null;
    });


    // --- Event Listeners and Initialization ---
    async function initializeConfigurator() {
        try {
            const fetchedConfig = await fetchConfigFromFile();
            Object.assign(config, fetchedConfig);
            // Create a deep copy of the fetched config to track changes
            originalConfig = JSON.parse(JSON.stringify(fetchedConfig));
            renderMainPanel();
            hideErrorMessage();
        } catch (error) {
            showErrorMessage(error.message);
            document.querySelectorAll('.edit-btn, .radio-group input, #save-main-btn').forEach(el => el.disabled = true);
        }
    }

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

    mainSaveBtn.addEventListener('click', async () => {
        if (!unsavedChanges) {
            showErrorMessage("No changes to save.");
            return;
        }
        mainSaveBtn.disabled = true; // Disable to prevent multiple clicks
        hideErrorMessage(); // Clear any main panel error before saving
        try {
            await saveConfigToFile(config);
            // If save is successful, update originalConfig and reset button
            originalConfig = JSON.parse(JSON.stringify(config)); // Update original after successful save
            setSaveButtonState(false); // Mark main save button green
            showErrorMessage("Configuration saved successfully!");
            renderMainPanel(); // Ensure main panel (especially repos list) is refreshed
        } catch (error) {
            showErrorMessage(error.message);
        } finally {
            mainSaveBtn.disabled = false; // Re-enable button
        }
    });

    // ############ MODIFIED SECTION ############
    document.querySelectorAll('.edit-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const panelId = e.target.dataset.panel;
            
            if (panelId === 'sd_full_dir_panel') {
                const currentConfigPath = config.sd_full_dir || '/';
                // The directory to list is the parent of the current path
                const pathToList = os.path.dirname(currentConfigPath);
                // The directory to pre-select is the actual current path
                const valueToSelect = currentConfigPath;
                loadDirectoryContent(pathToList, document.getElementById('sd_full_dir_list'), 'radio', valueToSelect, '', panelId);

            } else if (panelId === 'temp_struct_path_panel') {
                const currentConfigPath = config.temp_struct_path || '/';
                // The directory to list is the parent of the current path
                const pathToList = os.path.dirname(currentConfigPath);
                // The directory to pre-select is the actual current path
                const valueToSelect = currentConfigPath;
                loadDirectoryContent(pathToList, document.getElementById('temp_struct_path_list'), 'radio', valueToSelect, '', panelId);

            } else if (panelId === 'repos_to_search_paths_panel') {
                renderReposEditList();
            }
            openModal(panelId);
        });
    });
    // ############ END OF MODIFIED SECTION ############

    document.querySelectorAll('.modal .back-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const modalId = e.target.closest('.modal').id;
            closeModal(modalId);
            if (modalId === 'new_temp_dir_panel') {
                openModal('temp_struct_path_panel'); // Go back to the parent modal
            }
            // For 'add_new_repo_panel', also go back to its parent (repos_to_search_paths_panel)
            if (modalId === 'add_new_repo_panel') {
                openModal('repos_to_search_paths_panel');
            }
        });
    });

    document.querySelectorAll('.modal .save-modal-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const targetConfigKey = e.target.dataset.target;
            const modalId = e.target.closest('.modal').id;
            hideErrorMessage(modalId); // Clear modal-specific errors before processing

            if (targetConfigKey === 'sd_full_dir' || targetConfigKey === 'temp_struct_path') {
                const modal = document.getElementById(modalId);
                // The `data-selectedPath` is updated when a radio button is clicked
                const selectedPath = modal.dataset.selectedPath;

                if (selectedPath) {
                    config[targetConfigKey] = selectedPath;
                    document.getElementById(`${targetConfigKey}_value`).textContent = selectedPath;
                    checkForChanges();
                    closeModal(modalId);
                } else {
                    showErrorMessage("Please select a directory.", modalId);
                }
            } else if (targetConfigKey === 'repos_to_search_paths') {
                checkForChanges();
                closeModal(modalId);
                renderMainPanel(); // Force refresh of main panel's repos list after saving
            }
        });
    });

    document.querySelector('#temp_struct_path_panel .new-dir-btn').addEventListener('click', () => {
        closeModal('temp_struct_path_panel');
        openModal('new_temp_dir_panel');
        // Pre-fill the input with the current path from temp_struct_path_panel, then allow user to append
        document.getElementById('new_temp_dir_path').value = currentPathForModal + os.path.sep;
    });

    document.getElementById('create-new-dir-btn').addEventListener('click', async () => {
        const newDirPathInput = document.getElementById('new_temp_dir_path');
        const newDirPath = newDirPathInput.value.trim();
        const modalId = 'new_temp_dir_panel';

        if (!newDirPath) {
            showErrorMessage("Please enter a directory name.", modalId);
            return;
        }
        
        hideErrorMessage(modalId);
        try {
            await createDirectory(newDirPath, modalId);
            config.temp_struct_path = newDirPath; // Update config with the newly created directory
            document.getElementById('temp_struct_path_value').textContent = newDirPath;
            checkForChanges();
            closeModal(modalId);
            openModal('temp_struct_path_panel'); // Go back to the temp structure panel
            // And force it to reload content at the newly created path to show the new dir
            loadDirectoryContent(newDirPath, document.getElementById('temp_struct_path_list'), 'radio', newDirPath, '', 'temp_struct_path_panel');
        } catch (error) {
            // Error is already shown by createDirectory
        }
    });

    document.querySelector('#repos_to_search_paths_panel .add-new-repo-btn').addEventListener('click', () => {
        closeModal('repos_to_search_paths_panel');
        // Initial path for adding repos should be the predefined_repo_base_dir from config
        const initialAddRepoPath = config.predefined_repo_base_dir || '/';
        loadDirectoryContent(initialAddRepoPath, document.getElementById('add_repo_dir_list'), 'add', '', initialAddRepoPath, 'add_new_repo_panel');
        openModal('add_new_repo_panel');
    });

    // Simple polyfill for os.path.join and dirname for client-side path manipulation
    const os = {
        path: {
            // Using a simple separator for client-side, Python uses os.path.sep
            sep: '/', 
            join: (...parts) => {
                // Filter out empty parts and join with separator, handle leading/trailing slashes
                let joined = parts.filter(p => p !== '').map(p => p.replace(new RegExp(`^${os.path.sep}|${os.path.sep}$`, 'g'), '')).join(os.path.sep);
                // Ensure it starts with '/' if it's an absolute path that started with '/'
                if (parts[0] && parts[0].startsWith(os.path.sep) && !joined.startsWith(os.path.sep)) {
                    joined = os.path.sep + joined;
                }
                return joined;
            },
            dirname: (path) => {
                if (path === os.path.sep) return os.path.sep;
                // Remove trailing separator before splitting to handle root correctly
                const normalizedPath = path.endsWith(os.path.sep) && path.length > 1 ? path.slice(0, -1) : path;
                const parts = normalizedPath.split(os.path.sep).filter(p => p !== '');
                if (parts.length <= 1) return os.path.sep; 
                return os.path.sep + parts.slice(0, -1).join(os.path.sep);
            }
        }
    };

    initializeConfigurator();
});
